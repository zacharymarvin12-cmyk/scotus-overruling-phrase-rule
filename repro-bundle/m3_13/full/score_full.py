"""M3-13 full-run scoring driver (PROVISIONAL outputs, pending Critic Stage-2). Runs frozen rule arms (rules/rules_m3_13.py 0f4f4b4d), parses the completed LLM arm
(full/llm_full_results.jsonl e645e64e), and calls frozen full/decide_full.py (2158e4ef) ONCE. Writes full/results_full.json. Reads no file it is not told to; edits no frozen file.
Pair/negative construction is identical to full/build_full_inputs.py and pilot/run_pilot.py (consistency asserted against full_pairs.jsonl and the pilot arm outputs).
Critic caller notes (CR_M3_13_DECIDE_VERIF_20261211 cadd551f): N1 analyst=None for items outside Analyst's 20; N2 never the string 'False'; N3 adj None or valid codes on every row; N4 native ints."""
import json,re,sys,os,csv,hashlib,math,collections,time
import numpy as np
B='/workspace/lab/projects/m3_13/'; F=B+'full/'; PD=B+'pilot/'
sys.path.insert(0,B+'rules'); sys.path.insert(0,F)
import rules_m3_13 as R
import decide_full as D
SEED=D.SEED; BREP=D.B_DEFAULT
def sha(p): return hashlib.sha256(open(p,'rb').read()).hexdigest()
# ------------------------------------------------------------------ 0. frozen hash gate
EXPECT={B+'PREREG_M3_13.md':'7e00ef83',B+'PHRASE_RULES_M3_13.md':'6170d800',B+'rules/rules_m3_13.py':'0f4f4b4d',B+'rules/llm_prompt_m3_13.txt':'176912bb',B+'rules/yesno.gbnf':'da661176',
        B+'AMENDMENTS.md':'63186a37',F+'full_pairs.jsonl':'b8d91b22',F+'GATES_FULL.json':'ba34fc08',F+'decide_full.py':'2158e4ef',F+'llm_full_results.jsonl':'e645e64e9019d3b54e31c0b80825bf5bbe1cbb221819c9d17a1f878ab953b85f'}
HASHES={}
for p,e in EXPECT.items():
    h=sha(p); assert h.startswith(e),('hash mismatch',p,h); HASHES[p.replace(B,'')]=h
for l in open(F+'TEXTS_FULL.sha256'):
    h,fn=l.split(); assert sha(F+fn)==h,('text hash mismatch',fn)
HASHES['full/TEXTS_FULL.sha256']=sha(F+'TEXTS_FULL.sha256')
# ------------------------------------------------------------------ 1. completeness of the LLM arm
man=[json.loads(l) for l in open(F+'full_pairs.jsonl')]
res_lines=open(F+'llm_full_results.jsonl').read().split('\n'); assert res_lines[-1]==''; res_lines=res_lines[:-1]
res=[json.loads(l) for l in res_lines]
rid=[r['id'] for r in res]
comp=dict(manifest_lines=len(man),result_lines=len(res),unique_result_ids=len(set(rid)),missing=len({m['id'] for m in man}-set(rid)),extra=len(set(rid)-{m['id'] for m in man}),duplicates=len(rid)-len(set(rid)),
          parse_errors=0,unparsed_answers=sum(1 for r in res if r['answer'] not in ('yes','no')))
assert comp['manifest_lines']==1306==comp['result_lines']==comp['unique_result_ids'] and comp['missing']==0 and comp['extra']==0 and comp['duplicates']==0 and comp['unparsed_answers']==0,comp
LLM={r['id']:(r['answer']=='yes') for r in res}
secs=[r['secs'] for r in res]; llm_timing=dict(n=len(res),total_secs=round(sum(secs)),median_secs=float(np.median(secs)),items_over_150s=int(sum(1 for s in secs if s>150)))
# ------------------------------------------------------------------ 2. rebuild pairs and score rule arms (same construction as build_full_inputs.py / run_pilot.py)
L=json.load(open(B+'linkage/LINKAGE_FINAL.json')); CAPM={c['id']:c for c in json.load(open(B+'linkage/cap_meta_us.json'))}
P=json.load(open(B+'linkage/table_parsed.json')); PO={p['order']:p for p in P}
orders=sorted(p['order'] for p in P if p['overruling_year']<=2014); assert len(orders)==221
src=open(B+'pilot/run_pilot.py').read()
exec(src.split('# ---- short_name')[1].split('# ---- Stage 1')[0].split('\n',1)[1])   # short_name, pats_from_cites, generic_cite_pat, wilson
R1_NOABANDON=re.compile(r"\b(?:overrul(?:e|ed|es|ing)|no longer good law|disapprov(?:e|ed|es|ing))\b",re.I)   # H13
ARMS=['B0','R1','R2','R3','R1_cite_only']
pairs=[]; missing_rows=[]; rowinfo={}
t_start=time.time()
for o in orders:
    fn=F+f'texts/{o}.json'
    if not os.path.exists(fn): missing_rows.append(o); continue
    J=json.load(open(fn)); cb=J['casebody']; ops=cb.get('opinions',[])
    prim=[i for i,op in enumerate(ops) if not re.search('dissent|concurr',str(op.get('type') or ''),re.I)]
    sc={'P':R.normalise(' '.join(ops[i]['text'] for i in prim)),'A':R.normalise(' '.join(op['text'] for op in ops)),'B':R.normalise((cb.get('head_matter') or '')+' '+' '.join(op['text'] for op in ops))}
    if not sc['P'].strip(): missing_rows.append(o); continue
    pos=[c for c in L if c['row']==o and c['comp'].startswith('OVERRULED')]; listed={c['cap_id'] for c in pos if c['cap_id']}; own=J['id']
    rowinfo[o]=dict(year=PO[o]['overruling_year'],reg_cite=bool(PO[o]['reg_cite_matched']))
    def score(id_,kind,cp,npat,extra):
        rec=dict(id=id_,row=o,kind=kind,**extra)
        sp=R.spans(sc['P'],list(cp)+([npat] if npat else [])); rec['n_spans']=len(sp); rec['name_only']=(len(cp)==0)
        for s in 'PAB':
            r=R.evaluate_pair(sc[s],list(cp),npat)
            for a in ARMS: rec[f'{a}_{s}']=bool(r[a])
        rec['R1_noabandon_P']=(R.fires_window(sc['P'],sp,R1_NOABANDON) if sp else False)
        rec['LLM']=LLM[id_]; pairs.append(rec)
    for c in pos:
        cp=pats_from_cites(c['cap_cites']) if c['cap_id'] else []
        if not c['cap_id'] and c['cite']:
            m=re.match(r'(\d+) U.S. (\d+)',c['cite']); cp=R.cite_patterns(m.group(1),m.group(2)) if m else []
        npat=R.name_pattern(c['short_name']) if c['short_name'] else None
        score(f'{o}-POS-{c["comp"]}','POS',cp,npat,dict(cap_id=c['cap_id']))
    cands={}
    for ct in J.get('cites_to',[]):
        if ct.get('opinion_index') not in prim: continue
        ids=ct.get('case_ids') or []
        if not ids: continue
        cid=ids[0]
        if cid in listed or cid==own or cid in cands: continue
        cands[cid]=ct
    pool=sorted(cands); rng=np.random.default_rng(20261210+o)
    draw=sorted(int(x) for x in rng.choice(pool,min(5,len(pool)),replace=False)) if pool else []
    for cid in draw:
        ct=cands[cid]; cite=ct.get('cite') or ''
        cp=pats_from_cites([cite]) or ([generic_cite_pat(cite)] if cite.strip() else [])
        meta=CAPM.get(cid); sn=short_name(meta['abbr']) if meta else None; npat=R.name_pattern(sn) if sn else None
        score(f'{o}-NEG-{cid}','NEG',cp,npat,dict(cap_id=cid,span_type=('US-cite' if pats_from_cites([cite]) else 'other-cite')+('+name' if npat else '')))
# consistency with the manifest the LLM arm used
mid={m['id']:m for m in man}
assert {p['id'] for p in pairs}==set(mid)-{m['id'] for m in man if m['row'] in missing_rows},'pair set differs from manifest'
assert all(int(p['n_spans'])==mid[p['id']]['n_spans'] and (p['n_spans']>0)==mid[p['id']]['B0'] for p in pairs),'span count differs from manifest'
# consistency with the pilot run (same code path, pilot_pairs.tsv 35460026)
pp=list(csv.DictReader(open(PD+'pilot_pairs.tsv'),delimiter='\t')); bykey={(p['row'],p['kind'],p['cap_id']):p for p in pairs}
nchk=0
for q in pp:
    k=(int(q['row']),q['kind'],q['cap_id'] if q['cap_id'] not in ('','None') else None)
    k2=[x for x in pairs if x['row']==k[0] and x['kind']==k[1] and str(x['cap_id'])==str(q['cap_id'])]; assert len(k2)==1,k
    for a in ARMS: assert str(k2[0][f'{a}_P'])==q[f'{a}_P'],('pilot mismatch',k,a); 
    nchk+=1
T=len(orders)-len(missing_rows); assert T==220 and missing_rows==[46]
rows_text=sorted(rowinfo)
posp=[p for p in pairs if p['kind']=='POS']; negp=[p for p in pairs if p['kind']=='NEG']
# ------------------------------------------------------------------ 3. recall tables
def rowhit(arm,scope='P',rows=None,key=None):
    key=key or f'{arm}_{scope}'; rows=rows_text if rows is None else rows
    return {o:any(p[key] for p in posp if p['row']==o) for o in rows}
def rec(h,extra=None):
    k=int(sum(h.values())); n=len(h); lo,hi=wilson(k,n) if n else (None,None)
    d=dict(k=k,n=int(n),p=(k/n if n else None),wilson95=[lo,hi]); d.update(extra or {}); return d
HIT={a:rowhit(a) for a in ARMS}; HIT['R1_noabandon']=rowhit(None,key='R1_noabandon_P'); HIT['LLM']=rowhit(None,key='LLM')
HIT['R1_A']=rowhit('R1','A'); HIT['R1_B']=rowhit('R1','B'); HIT['R2_A']=rowhit('R2','A'); HIT['R3_A']=rowhit('R3','A')
dec_recall={a:rec(h) for a,h in HIT.items()}
B0=dec_recall['B0']['k']/dec_recall['B0']['n']
GATES=json.load(open(F+'GATES_FULL.json')); assert GATES['B0_decision_level']['k']==dec_recall['B0']['k'] and GATES['B0_decision_level']['n']==dec_recall['B0']['n'],'B0 differs from the gate file'
# pair-level (positive pairs of rows with text), cluster bootstrap CIs
def per_row_pairs(key): return [[int(p[key]) for p in posp if p['row']==o] for o in rows_text]
pair_level={}
for nm,key in [('B0','B0_P'),('R1','R1_P'),('R2','R2_P'),('Lab_R3','R3_P'),('R1_cite_only','R1_cite_only_P'),('LLM','LLM')]:
    g=per_row_pairs(key); ci=D.pair_level_recall_ci(g,B=BREP,seed=SEED); pair_level[nm]=dict(k=int(sum(map(sum,g))),n=int(sum(map(len,g))),**ci)
all_listed={nm:rec({o:all(p[key] for p in posp if p['row']==o) for o in rows_text}) for nm,key in [('R1','R1_P'),('R2','R2_P'),('Lab_R3','R3_P'),('LLM','LLM')]}
# ------------------------------------------------------------------ 4. FPR (negatives): raw cluster-bootstrap, adjudication bounds
rows_neg=sorted({p['row'] for p in negp}); NEG_BY_ROW={o:[p for p in negp if p['row']==o] for o in rows_neg}
def fpr_arm(key): return D.fpr([[int(p[key]) for p in NEG_BY_ROW[o]] for o in rows_neg],B=BREP,seed=SEED)
FPRKEY={'B0':'B0_P','R1':'R1_P','R2':'R2_P','Lab_R3':'R3_P','R1_cite_only':'R1_cite_only_P','LLM':'LLM','R1_noabandon':'R1_noabandon_P'}
fpr_raw={nm:dict(k=int(sum(p[k] for p in negp)),n=len(negp),**fpr_arm(k)) for nm,k in FPRKEY.items()}
# adjudication codes: Scout pilot (bb5701f0) for pilot negatives; Analyst blind 8 (d92eac99); full-run negatives outside the pilot are unadjudicated (None)
S=list(csv.DictReader(open(PD+'SCOUT_ADJUDICATION_PILOT_FILLED.tsv'),delimiter='\t'))
BP=list(csv.DictReader(open(PD+'ANALYST_BLIND_PILOT.tsv'),delimiter='\t')); AC=list(csv.DictReader(open(PD+'ANALYST_BLIND_CODES.tsv'),delimiter='\t'))
scout={}
for r in S:
    if r['pair_kind']=='NEG':
        assert r['SCOUT_VERDICT'] in ('TRUE_OVERRULING','FALSE_POSITIVE'),r['SCOUT_VERDICT']
        scout[(int(r['row_order']),str(r['cap_id']))]=r['SCOUT_VERDICT']; 
sc_key={(int(r['row_order']),r['cited_case'].strip(),r['cited_cite'].strip()):(int(r['row_order']),str(r['cap_id'])) for r in S if r['pair_kind']=='NEG'}
analyst={}
for b,a in zip(BP,AC):
    assert b['blind_item']==a['blind_item']; analyst[sc_key[(int(b['row_order']),b['cited_case'].strip(),b['cited_cite'].strip())]]=a['code']
assert len(analyst)==8
def adj_code(p):
    k=(p['row'],str(p['cap_id'])); s=scout.get(k)
    if s is None: return None
    return D.adjudicate(s, analyst.get(k))      # N1: analyst=None when absent (never '')
def flags_for(key):
    out=[]
    for o in rows_neg:
        for p in NEG_BY_ROW[o]:
            fl=int(p[key]); out.append(dict(row=int(o),flag=fl,adj=(adj_code(p) if fl else None)))   # N3: None on unflagged rows
    return out
corr={}
for nm,key in [('R1','R1_P'),('R2','R2_P'),('Lab_R3','R3_P'),('R1_cite_only','R1_cite_only_P')]:
    corr[nm]=D.corrected_fpr_bounds(flags_for(key),B=BREP,seed=SEED)
n_pilot_flag_adjudicated=sum(1 for f in flags_for('R1_P') if f['flag'] and f['adj'] is not None)
fpr_by_type={t:dict(k=int(sum(p['R1_P'] for p in negp if p['span_type']==t)),n=int(sum(1 for p in negp if p['span_type']==t))) for t in sorted({p['span_type'] for p in negp})}
# ------------------------------------------------------------------ 5. paired comparisons vs R1 (decision level) and R1 vs LLM FPR
def paired(a,b):
    ha,hb=HIT[a],HIT[b]; aa=int(sum(1 for o in rows_text if ha[o] and hb[o])); bb=int(sum(1 for o in rows_text if ha[o] and not hb[o])); cc=int(sum(1 for o in rows_text if not ha[o] and hb[o])); dd=int(sum(1 for o in rows_text if not ha[o] and not hb[o]))
    lo,hi=D.newcombe_paired_diff(aa,bb,cc,dd); return dict(table=dict(both=aa,only_first=bb,only_second=cc,neither=dd),diff=(bb-cc)/len(rows_text),newcombe_paired_ci95=[lo,hi],mcnemar_exact_p=D.mcnemar_exact(bb,cc))
paired_dec={f'R1_vs_{nm}':paired('R1',k) for nm,k in [('R2','R2'),('Lab_R3','R3'),('LLM','LLM'),('B0','B0')]}
def paired_fpr_boot(ka,kb):
    cl=np.array([[sum(int(p[ka]) for p in NEG_BY_ROW[o]),sum(int(p[kb]) for p in NEG_BY_ROW[o]),len(NEG_BY_ROW[o])] for o in rows_neg],dtype=float); m=len(cl)
    rng=np.random.default_rng(SEED); d=[]
    for _ in range(BREP):
        s=cl[rng.integers(0,m,m)]; den=s[:,2].sum(); d.append((s[:,0].sum()-s[:,1].sum())/den)
    est=(cl[:,0].sum()-cl[:,1].sum())/cl[:,2].sum(); lo,hi=np.percentile(d,[2.5,97.5]); return dict(diff=float(est),lo=float(lo),hi=float(hi),B=BREP,seed=SEED)
paired_fpr={'R1_minus_LLM':paired_fpr_boot('R1_P','LLM'),'R1_minus_R2':paired_fpr_boot('R1_P','R2_P'),'R1_minus_Lab_R3':paired_fpr_boot('R1_P','R3_P')}
# precision at stated prevalences (PREREG E.i)
def prec(Rr,Fp,pi): return Rr*pi/(Rr*pi+Fp*(1-pi))
precision={nm:{str(pi):prec(dec_recall[rk]['p'],fpr_raw[nm]['estimate'],pi) for pi in (0.01,0.04,0.10)} for nm,rk in [('R1','R1'),('R2','R2'),('Lab_R3','R3'),('LLM','LLM')]}
# ------------------------------------------------------------------ 6. registered sensitivities (H1-H14)
sens={}
sens['H2_R1_cite_only']=dec_recall['R1_cite_only']; sens['H3_scopeA']=dict(R1=dec_recall['R1_A'],R2=dec_recall['R2_A'],Lab_R3=dec_recall['R3_A']); sens['H4_scopeB']=dec_recall['R1_B']
sens['H5_pair_level']=pair_level; sens['H5_all_listed']=all_listed
era=lambda o:'<=1937' if rowinfo[o]['year']<=1937 else '1938-2014'
sens['H6_era']={e:{nm:rec({o:HIT[nm][o] for o in rows_text if era(o)==e}) for nm in ('B0','R1','R2','R3','LLM')} for e in ('<=1937','1938-2014')}
sens['H6_era_R1_unpooled_diff']=D.subset_difference(*[int(x) for x in (sens['H6_era']['<=1937']['R1']['k'],sens['H6_era']['<=1937']['R1']['n'],sens['H6_era']['1938-2014']['R1']['k'],sens['H6_era']['1938-2014']['R1']['n'])])
nameonly_rows=sorted({p['row'] for p in posp if p['name_only']}); keep=[o for o in rows_text if o not in nameonly_rows]
sens['H7_name_only_rows_excluded']=dict(n_rows_excluded=len(nameonly_rows),rows=nameonly_rows,R1=rec({o:HIT['R1'][o] for o in keep}),B0=rec({o:HIT['B0'][o] for o in keep}),
    pair_level_R1_name_only_pairs=dict(k=int(sum(p['R1_P'] for p in posp if p['name_only'])),n=int(sum(1 for p in posp if p['name_only']))),pair_level_R1_cite_pairs=dict(k=int(sum(p['R1_P'] for p in posp if not p['name_only'])),n=int(sum(1 for p in posp if not p['name_only']))))
pilot_rows=sorted(D.PILOT_ROWS); sens['H8_pilot_excluded']={nm:rec({o:HIT[nm][o] for o in rows_text if o not in D.PILOT_ROWS}) for nm in ('B0','R1','R2','R3','LLM')}
sens['H8_pilot_only_R1']=rec({o:HIT['R1'][o] for o in rows_text if o in D.PILOT_ROWS})
sens['H13_R1_without_abandon']=dict(recall=dec_recall['R1_noabandon'],rows_detected_only_through_abandon=int(sum(1 for o in rows_text if HIT['R1'][o] and not HIT['R1_noabandon'][o])),FPR=fpr_raw['R1_noabandon'])
EXP=[int(l.split('\t')[0]) for l in list(open(B+'audit/EXPOSED_ROWS.tsv'))[1:]]
ex_keep=[o for o in rows_text if o not in EXP]; negx=[[int(p['R1_P']) for p in NEG_BY_ROW[o]] for o in rows_neg if o not in EXP]
sens['H14_exposed_rows_excluded']=dict(rows=EXP,B0=rec({o:HIT['B0'][o] for o in ex_keep}),R1=rec({o:HIT['R1'][o] for o in ex_keep}),FPR_R1=D.fpr(negx,B=BREP,seed=SEED))
sens['H12_post2014_secondary']='not attempted (requires all 16 slip-opinion texts; no fetch was made)'
# CITE118 / NAME103 split (AM2 / m9)
cite_rows=[o for o in rows_text if rowinfo[o]['reg_cite']]; name_rows=[o for o in rows_text if not rowinfo[o]['reg_cite']]
split={}
for nm in ('B0','R1','R2','R3','LLM'):
    kc=int(sum(HIT[nm][o] for o in cite_rows)); kn=int(sum(HIT[nm][o] for o in name_rows))
    split[nm]=dict(CITE118=dict(k=kc,n=len(cite_rows),p=kc/len(cite_rows),wilson95=list(wilson(kc,len(cite_rows)))),NAME103=dict(k=kn,n=len(name_rows),p=kn/len(name_rows),wilson95=list(wilson(kn,len(name_rows)))),diff=D.subset_difference(kc,len(cite_rows),kn,len(name_rows)))
# ------------------------------------------------------------------ 7. the single decide() call
f4k,f4n=D.f4_counts(HIT['R1'])
K=int(dec_recall['R1']['k']); kc,nc=int(split['R1']['CITE118']['k']),int(split['R1']['CITE118']['n']); kn,nn=int(split['R1']['NAME103']['k']),int(split['R1']['NAME103']['n'])
flags_R1=flags_for('R1_P'); fb=corr['R1']
dec=D.decide(T=int(T),B0=float(B0),k=K,U=int(GATES['unresolved_overruled_components']['U']),f4_k=int(f4k),f4_n=int(f4n),fpr_raw_hi=float(fb['raw']['hi']),fpr_bounds=fb,
             subsets={'CITE118 vs NAME103':(kc,nc,kn,nn)},scopeA=dec_recall['R1_A']['p'],scopeB=dec_recall['R1_B']['p'],missing_rows=[int(x) for x in missing_rows],cl_bulk_covers_row46=False)
# adjudication need (registered: up to 50 R1-flagged negatives, seed 20261210)
fl_ids=sorted(p['id'] for p in negp if p['R1_P'] and (p['row'],str(p['cap_id'])) not in scout)
rng=np.random.default_rng(SEED); draw=sorted(str(x) for x in rng.choice(fl_ids,min(50,len(fl_ids)),replace=False)) if fl_ids else []
adjn=dict(R1_flagged_negatives_total=int(sum(p['R1_P'] for p in negp)),R1_flagged_already_adjudicated_pilot=int(n_pilot_flag_adjudicated),R1_flagged_unadjudicated=len(fl_ids),
  kill_sublabel_needs_adjudication=(dec['f3_call']=='KILL'),registered_sample_size=min(50,len(fl_ids)),sample_ids_seed_20261210=draw,
  note='Reading of PREREG E.i: 50 drawn without replacement (default_rng(20261210).choice) from the sorted ids of R1-flagged full-run negatives not adjudicated in the pilot. Ids only; no text opened; nothing sent to Scout.')
pilot_sub=[p for p in negp if p['row'] in D.PILOT_ROWS]
out=dict(status='PROVISIONAL - PENDING CRITIC STAGE-2 REVIEW',generated=time.strftime('%Y-%m-%d %H:%M:%S %Z'),seed=SEED,B=BREP,hashes=HASHES,llm_completeness=comp,llm_timing=llm_timing,
  pilot_consistency_pairs_checked=nchk,coverage=dict(T=T,missing_rows=missing_rows,B0=B0,B0_wilson95=list(wilson(dec_recall['B0']['k'],dec_recall['B0']['n'])),n_pos_pairs=len(posp),n_neg_pairs=len(negp),
  pos_pairs_zero_spans=int(sum(1 for p in posp if p['n_spans']==0)),neg_pairs_zero_spans=int(sum(1 for p in negp if p['n_spans']==0)),zero_span_positive_ids=sorted(p['id'] for p in posp if p['n_spans']==0)),
  decision_level=dec_recall,pair_level=pair_level,all_listed=all_listed,fpr_raw=fpr_raw,fpr_corrected=corr,fpr_by_span_type=fpr_by_type,paired_decision=paired_dec,paired_fpr=paired_fpr,precision_at_prevalence=precision,
  split_CITE118_NAME103=split,sensitivities=sens,decide_inputs=dict(T=int(T),B0=float(B0),k=K,U=int(GATES['unresolved_overruled_components']['U']),f4_k=int(f4k),f4_n=int(f4n),fpr_raw_hi=float(fb['raw']['hi']),subsets=[kc,nc,kn,nn],missing_rows=missing_rows,cl_bulk_covers_row46=False),
  decide=dec,adjudication_need=adjn,runtime_seconds=round(time.time()-t_start))
def clean(x):
    if isinstance(x,dict): return {str(k):clean(v) for k,v in x.items()}
    if isinstance(x,(list,tuple)): return [clean(v) for v in x]
    if isinstance(x,(np.integer,)): return int(x)
    if isinstance(x,(np.floating,)): return float(x)
    if isinstance(x,(np.bool_,)): return bool(x)
    return x
json.dump(clean(out),open(F+'results_full.json','w'),indent=1)
with open(F+'pair_scores_full.tsv','w',newline='') as f:
    keys=sorted({k for p in pairs for k in p}); w=csv.DictWriter(f,fieldnames=keys,delimiter='\t'); w.writeheader(); [w.writerow(p) for p in pairs]
print('DONE terminal=',dec['terminal'],'recorded=',dec['recorded_call'],'flags=',dec['flags'],'R1',dec_recall['R1']['k'],'/',dec_recall['R1']['n'])
