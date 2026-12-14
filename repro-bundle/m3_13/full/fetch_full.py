"""M3-13 full-run text fetch (PREREG §I step 6 / AM6 / AM8). CAP static only ($0, no login). Reuses the 25 pilot texts (hash-checked).
Writes full/fetch_full_log.json and full/TEXTS_FULL.sha256. No rules are run here."""
import json,os,sys,time,hashlib,shutil,urllib.request
B='/workspace/lab/projects/m3_13/'; F=B+'full/'
L=json.load(open(B+'linkage/LINKAGE_FINAL.json')); P=json.load(open(B+'linkage/table_parsed.json'))
orders=sorted(p['order'] for p in P if p['overruling_year']<=2014); assert len(orders)==221
ph={l.split()[1].split('/')[-1]:l.split()[0] for l in open(B+'pilot/TEXTS.sha256')}
log=[]
for o in orders:
    fn=F+f'texts/{o}.json'; comp=[c for c in L if c['row']==o and c['comp']=='OVERRULING'][0]
    if os.path.exists(fn): log.append((o,'have')); continue
    pf=B+f'pilot/texts/{o}.json'
    if os.path.exists(pf):
        assert hashlib.sha256(open(pf,'rb').read()).hexdigest()==ph[f'{o}.json']; shutil.copy(pf,fn); log.append((o,'pilot-copy')); continue
    if not comp['cap_id']: log.append((o,'NO_CAP_RECORD')); continue
    url=f"https://static.case.law/us/{comp['cap_vol']}/cases/{comp['cap_file']}.json"
    ok=False
    for k in range(3):
        try:
            d=urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'lab-fulltext/1.0'}),timeout=60).read()
            json.loads(d); open(fn,'wb').write(d); log.append((o,url,200)); ok=True; break
        except Exception as e: err=repr(e); time.sleep(2)
    if not ok: log.append((o,url,err))
    time.sleep(0.3)
json.dump(log,open(F+'fetch_full_log.json','w'))
with open(F+'TEXTS_FULL.sha256','w') as f:
    for o in orders:
        fn=F+f'texts/{o}.json'
        if os.path.exists(fn): f.write(hashlib.sha256(open(fn,'rb').read()).hexdigest()+f'  texts/{o}.json\n')
print('done',len(os.listdir(F+'texts')),[x for x in log if len(x)==2 and x[1]=='NO_CAP_RECORD' or (len(x)==3 and x[2]!=200)])
