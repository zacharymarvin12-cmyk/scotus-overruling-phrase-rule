"""M3-13 FULL LLM arm (secondary, non-gating), runtime revision 2 (AM9). Inference definition is UNCHANGED from run_llm_full.fecf9f96.py:
Qwen2.5-7B-Instruct Q4_K_M (llama.cpp b12438), frozen prompt rules/llm_prompt_m3_13.txt (176912bb) + grammar rules/yesno.gbnf (da661176),
-c 4096 -np 1, /completion with n_predict 4, temperature 0, top_k 1, seed 20261210, grammar. Changed (runtime only, AM9): thread count (default 3, -t/-tb),
model load mode 'none' (no mmap: weights stay resident, cannot be evicted by page-cache pressure), and the low-RAM abort replaced by pause-and-wait.
Launch ONLY as:  flock /workspace/lab/cpu2.lock nice -n 19 taskset -c 2,3,4 python3 -u full/run_llm_full.py   (no -w; cores 6-7 stay free).
Resumable: results appended per item to llm_full_results.jsonl (fsync); completed ids are skipped; a truncated last line is cut off before appending.
Options (verification only): --results PATH --skip-from PATH --limit N --threads T --mmap --port P.  --dry-run needs no server and no lock."""
import json,re,sys,os,time,subprocess,urllib.request,hashlib,signal,atexit,argparse
os.environ['TZ']='America/New_York'; time.tzset()
B='/workspace/lab/projects/m3_13/'; F=B+'full/'
ap=argparse.ArgumentParser(); ap.add_argument('--dry-run',action='store_true'); ap.add_argument('--results',default=F+'llm_full_results.jsonl')
ap.add_argument('--skip-from',default=None); ap.add_argument('--limit',type=int,default=None); ap.add_argument('--threads',type=int,default=3)
ap.add_argument('--mmap',action='store_true'); ap.add_argument('--port',type=int,default=18914); ap.add_argument('--quiet-answers',action='store_true')
A=ap.parse_args(); RES=A.results; SKIP=A.skip_from or RES; PROD=(RES==F+'llm_full_results.jsonl')
BIN='/workspace/lab/i1_ledger/bin/llama-b12438/llama-server'; MODEL='/workspace/lab/i1_ledger/models/qwen2.5-7b-instruct-q4_k_m-00001-of-00002.gguf'
E=lambda k,d:int(os.environ.get(k,d))   # env overrides exist only to test the pause path on synthetic thresholds; production uses the defaults
LOW_MB=E('M313_LOW_MB',2048); RESUME_MB=E('M313_RESUME_MB',3000); LOAD_MB=E('M313_LOAD_MB',7000); RESTART_AFTER_S=E('M313_RESTART_AFTER_S',900); MAX_BACKOFF=300; BACK0=E('M313_BACK0',30); REQ_TIMEOUT=7200
def sha(p): return hashlib.sha256(open(p,'rb').read()).hexdigest()
def avail_mb(): return int(re.search(r'MemAvailable:\s+(\d+)',open('/proc/meminfo').read()).group(1))//1024
def P(*a): print(time.strftime('%Y-%m-%d %H:%M:%S %Z'),*a,flush=True)
assert sha(B+'rules/llm_prompt_m3_13.txt').startswith('176912bb'),'prompt hash changed'
assert sha(B+'rules/yesno.gbnf').startswith('da661176'),'grammar hash changed'
tmpl=open(B+'rules/llm_prompt_m3_13.txt').read(); grammar=open(B+'rules/yesno.gbnf').read()
sys_t=tmpl.split('USER:')[0].replace('SYSTEM:','').strip(); usr_t=tmpl.split('USER:')[1].strip()
items=[json.loads(l) for l in open(F+'full_pairs.jsonl')]
assert len({i['id'] for i in items})==len(items)
# decoding parameters: identical to the first-launch runner and to pilot/llm_throughput.py
DECODE=dict(n_predict=4,temperature=0,top_k=1,seed=20261210)
def build(it):
    u=usr_t.format(**it['fields']); assert u==it['prompt_user'],'prompt drift '+it['id']
    return f"<|im_start|>system\n{sys_t}<|im_end|>\n<|im_start|>user\n{u}<|im_end|>\n<|im_start|>assistant\n"
def read_done(path):
    d=set()
    if os.path.exists(path):
        for l in open(path):
            try: d.add(json.loads(l)['id'])
            except Exception: pass
    return d
if A.dry_run:
    for it in items: build(it)
    P('DRY-RUN OK items',len(items),'pos',sum(i['kind']=='POS' for i in items),'neg',sum(i['kind']=='NEG' for i in items),'done',len(read_done(SKIP)),'model_exists',os.path.exists(MODEL),'server_exists',os.path.exists(BIN),'mem_MB',avail_mb(),'threads',A.threads,'load_mode','mmap' if A.mmap else 'none')
    sys.exit(0)
# ---- repair: cut a truncated last line (crash mid-write) so appends stay valid JSONL; never rewrites complete lines
if os.path.exists(RES):
    raw=open(RES,'rb').read()
    if raw and not raw.endswith(b'\n'):
        cut=raw.rfind(b'\n')+1; open(RES,'wb').write(raw[:cut]); P('repaired truncated last line; kept',raw[:cut].count(b'\n'),'lines')
done=read_done(SKIP)|read_done(RES)
todo=[i for i in items if i['id'] not in done]
P('start; items',len(items),'done',len(done),'todo',len(todo),'mem_MB',avail_mb(),'threads',A.threads,'load_mode','mmap' if A.mmap else 'none','affinity',sorted(os.sched_getaffinity(0)))
srv=None
def start_server():
    global srv
    cmd=[BIN,'-m',MODEL,'-t',str(A.threads),'-tb',str(A.threads),'-c','4096','-np','1','--port',str(A.port),'--host','127.0.0.1']
    if not A.mmap: cmd+=['-lm','none']
    srv=subprocess.Popen(cmd,stdout=open(RES+'.server.log' if not PROD else F+'llm_full_server.log','a'),stderr=subprocess.STDOUT,env={**os.environ,'OMP_NUM_THREADS':str(A.threads)})
    t0=time.time()
    while time.time()-t0<1800:
        if srv.poll() is not None: P('server exited during load rc',srv.returncode); return False
        try: urllib.request.urlopen(f'http://127.0.0.1:{A.port}/health',timeout=5).read(); P('server up; load_seconds',round(time.time()-t0,1),'mem_after_load_MB',avail_mb()); return True
        except Exception: time.sleep(3)
    return False
def stop_server():
    global srv
    if srv is not None:
        try: srv.terminate(); srv.wait(timeout=60)
        except Exception:
            try: srv.kill()
            except Exception: pass
        srv=None
atexit.register(stop_server); signal.signal(signal.SIGTERM,lambda s,f:(stop_server(),sys.exit(143)))
def wait_ram_before_request():
    """Pause (never abort) while MemAvailable < LOW_MB; resume at RESUME_MB. After RESTART_AFTER_S of pause, stop llama-server to release its RAM,
    wait for LOAD_MB, and restart it. Backoff 30 s -> 300 s. Logged."""
    global srv
    if avail_mb()>=LOW_MB and srv is not None: return
    t0=time.time(); back=BACK0; stopped=False; P('PAUSE low RAM: available_MB',avail_mb())
    while True:
        if srv is None and avail_mb()>=LOAD_MB:
            P('RESUME: restarting server; available_MB',avail_mb())
            if start_server(): 
                if avail_mb()>=LOW_MB: break
            else: stop_server()
        elif srv is not None and avail_mb()>=RESUME_MB: break
        if srv is not None and not stopped and time.time()-t0>RESTART_AFTER_S:
            P('PAUSE >',RESTART_AFTER_S,'s: stopping llama-server to release RAM; available_MB',avail_mb()); stop_server(); stopped=True
        time.sleep(back); back=min(MAX_BACKOFF,back*2)
        P('paused',int(time.time()-t0),'s; available_MB',avail_mb())
    P('RESUME after pause',int(time.time()-t0),'s; available_MB',avail_mb())
# ---- start: wait (not abort) until enough RAM to load
t0=time.time(); back=BACK0
while avail_mb()<LOAD_MB:
    P('waiting for RAM before load: available_MB',avail_mb()); time.sleep(back); back=min(MAX_BACKOFF,back*2)
if not start_server(): P('ABORT: server failed to start (read llm_full_server.log traceback before any re-run; ENG-34)'); sys.exit(4)
out=open(RES,'a'); n=0; t_run=time.time(); fails=0
for it in todo:
    if A.limit is not None and n>=A.limit: break
    while True:
        wait_ram_before_request()
        body=json.dumps(dict(prompt=build(it),grammar=grammar,**DECODE)).encode()
        t=time.time()
        try:
            r=json.load(urllib.request.urlopen(urllib.request.Request(f'http://127.0.0.1:{A.port}/completion',data=body,headers={'Content-Type':'application/json'}),timeout=REQ_TIMEOUT)); fails=0; break
        except Exception as e:
            fails+=1; P('request error',repr(e)[:200],'item',it['id'],'consecutive_fails',fails,'server_alive',srv is not None and srv.poll() is None)
            if fails>=3: P('ABORT: 3 consecutive request failures; read the server log before any re-run (ENG-34)'); sys.exit(7)
            stop_server(); time.sleep(30)
            while avail_mb()<LOAD_MB: P('waiting for RAM before server restart: available_MB',avail_mb()); time.sleep(60)
            if not start_server(): P('ABORT: server restart failed'); sys.exit(8)
    dt=time.time()-t; ans=r.get('content','').strip()
    out.write(json.dumps({'id':it['id'],'row':it['row'],'kind':it['kind'],'answer':ans,'parsed':ans in ('yes','no'),'secs':round(dt,1),'tokens':r.get('tokens_evaluated')})+'\n'); out.flush(); os.fsync(out.fileno()); n+=1
    if A.quiet_answers: pass
    if n%25==0 or A.limit: P('progress',n,'/',len(todo),'last_secs',round(dt,1),'last_tokens',r.get('tokens_evaluated'),'mean_s',round((time.time()-t_run)/n,1),'mem_MB',avail_mb())
out.close()
if PROD and n==len(todo): open(RES+'.sha256','w').write(sha(RES)+'  llm_full_results.jsonl\n'); P('COMPLETE',n,'items; sha256',sha(RES))
else: P('stopped after',n,'items (limit or partial)')
