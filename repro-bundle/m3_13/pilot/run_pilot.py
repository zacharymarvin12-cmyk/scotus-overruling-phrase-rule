"""M3-13 pilot runner. Uses frozen rules (rules/rules_m3_13.py 0f4f4b4d) and LINKAGE_FINAL.json (ff08021a). Never prints opinion text.
Stage 1 fetch (CAP static, CourtListener fallback not implemented unless a CAP fetch fails -> recorded). Stage 2 rules on pilot positives + same-opinion negatives."""
import json,re,sys,os,hashlib,math,urllib.request,time,csv
import numpy as np
sys.path.insert(0,'/workspace/lab/projects/m3_13/rules'); import rules_m3_13 as R
B='/workspace/lab/projects/m3_13/'; PD=B+'pilot/'
L=json.load(open(B+'linkage/LINKAGE_FINAL.json')); D=json.load(open(PD+'PILOT_DRAW.json'))
CAPM={c['id']:c for c in json.load(open(B+'linkage/cap_meta_us.json'))}
rows=D['pilot_rows']; os.makedirs(PD+'texts',exist_ok=True)
# ---- short_name: verbatim copy of linkage/build_linkage_final.py (consistency asserted below)
STOPNAME={'united states','state','states','people','commonwealth','city','county','board','company','town','district','territory','the'}
USSTATES={s.lower() for s in "Alabama Alaska Arizona Arkansas California Colorado Connecticut Delaware Florida Georgia Hawaii Idaho Illinois Indiana Iowa Kansas Kentucky Louisiana Maine Maryland Massachusetts Michigan Minnesota Mississippi Missouri Montana Nebraska Nevada Ohio Oklahoma Oregon Pennsylvania Tennessee Texas Utah Vermont Virginia Washington Wisconsin Wyoming".split()}|{'new hampshire','new jersey','new mexico','new york','north carolina','north dakota','rhode island','south carolina','south dakota','west virginia','district of columbia','puerto rico'}
def short_name(abbr):
    s=(abbr or '').replace('\u2019',"'")
    parts=re.split(r'\s+v\.?s?\.?\s+|\s+vs\.\s+',s,maxsplit=1)
    def clean(p):
        p=re.sub(r'^(ex parte|in re|the)\s+','',p.strip(),flags=re.I); p=re.split(r',|\s+ex rel\.',p)[0].strip()
        w=p.split(); return ' '.join(w[:2])
    cand=[clean(p) for p in parts]; first=cand[0]
    def bad(x): xl=x.lower(); return (not x) or xl in STOPNAME or xl in USSTATES or xl.startswith('united states') or xl.startswith('state of') or xl.startswith('city of') or xl.startswith('commonwealth')
    if bad(first) and len(cand)>1 and not bad(cand[1]): return cand[1]
    return None if bad(first) else first
assert all(short_name(c['cap_abbr'])==c['short_name'] for c in L if c['cap_id'])
USC=re.compile(r'^\s*(\d+)\s*U\.\s?S\.\s*(\d+)\s*$'); NOMC=re.compile(r'^\s*(\d+)\s+(Dall|Cranch|Wheat|Pet|How|Black|Wall)\.?\s+(\d+)\s*$')
def pats_from_cites(cites):
    ps=[]
    for ct in cites or []:
        m=USC.match(ct or '');  n=NOMC.match(ct or '')
        if m: ps+=R.cite_patterns(m.group(1),m.group(2))
        elif n: ps+=R.cite_patterns(nom=(n.group(1),n.group(2),n.group(3)))
    return ps
def generic_cite_pat(ct):
    toks=re.split(r'\s+',ct.strip()); return re.compile(r'(?<!\d)'+r'\s*'.join(re.escape(t) for t in toks)+r'(?!\d)')
def wilson(k,n,z=1.959963984540054):
    if n==0: return (None,None)
    ph=k/n; d=1+z*z/n; c=(ph+z*z/(2*n))/d; h=z*math.sqrt(ph*(1-ph)/n+z*z/(4*n*n))/d; return (round(c-h,4),round(c+h,4))
# ---- Stage 1: fetch
cov={}; fetchlog=[]
for o in rows:
    comp=[c for c in L if c['row']==o and c['comp']=='OVERRULING'][0]
    fn=PD+f'texts/{o}.json'
    if not os.path.exists(fn):
        if comp['cap_id'] is None: cov[o]='no CAP record'; continue
        url=f"https://static.case.law/us/{comp['cap_vol']}/cases/{comp['cap_file']}.json"
        try:
            data=urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'lab-pilot/1.0'}),timeout=60).read(); open(fn,'wb').write(data); fetchlog.append((o,url,200))
        except Exception as e:
            fetchlog.append((o,url,repr(e))); cov[o]='CAP fetch failed'; continue
        time.sleep(0.3)
    cov[o]='CAP'
json.dump({'coverage':cov,'fetchlog':fetchlog},open(PD+'fetch_log.json','w'),indent=0)
with open(PD+'TEXTS.sha256','w') as f:
    for o in rows:
        fn=PD+f'texts/{o}.json'
        if os.path.exists(fn): f.write(hashlib.sha256(open(fn,'rb').read()).hexdigest()+f'  texts/{o}.json\n')
# ---- Stage 2
types={}; per_pair=[]; dec={}; missing=[]
ARMS=['B0','R1','R2','R3','R1_cite_only']
for o in rows:
    fn=PD+f'texts/{o}.json'
    if not os.path.exists(fn): missing.append(o); continue
    J=json.load(open(fn)); cb=J['casebody']; ops=cb.get('opinions',[])
    for op in ops: types[str(op.get('type'))]=types.get(str(op.get('type')),0)+1
    prim_idx=[i for i,op in enumerate(ops) if not re.search('dissent|concurr',str(op.get('type') or ''),re.I)]
    scope={'P':R.normalise(' '.join(ops[i]['text'] for i in prim_idx)),'A':R.normalise(' '.join(op['text'] for op in ops)),
           'B':R.normalise((cb.get('head_matter') or '')+' '+' '.join(op['text'] for op in ops))}
    if not scope['P'].strip(): missing.append(o); continue
    pos=[c for c in L if c['row']==o and c['comp'].startswith('OVERRULED')]
    listed={c['cap_id'] for c in pos if c['cap_id']}; own=J['id']
    for c in pos:
        cp=pats_from_cites(c['cap_cites']) if c['cap_id'] else []
        if not c['cap_id'] and c['cite']:
            m=re.match(r'(\d+) U.S. (\d+)',c['cite']); cp=R.cite_patterns(m.group(1),m.group(2))
        npat=R.name_pattern(c['short_name']) if c['short_name'] else None
        rec={'row':o,'kind':'POS','comp':c['comp'],'cap_id':c['cap_id'],'cite_spans':0,'name_span':bool(npat),'span_type':'cite+name' if npat else 'cite'}
        for sc in 'PAB':
            r=R.evaluate_pair(scope[sc],cp,npat)
            for a in ARMS: rec[f'{a}_{sc}']=r[a]
        rec['cite_spans']=len(R.spans(scope['P'],cp))
        per_pair.append(rec)
    # negatives
    cands={}
    for ct in J.get('cites_to',[]):
        if ct.get('opinion_index') not in prim_idx: continue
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
        rec={'row':o,'kind':'NEG','comp':'NEG','cap_id':cid,'neg_cite':cite,'name_span':bool(npat),'span_type':('US-cite' if pats_from_cites([cite]) else 'other-cite')+('+name' if npat else '')}
        for sc in 'PAB':
            r=R.evaluate_pair(scope[sc],cp,npat)
            for a in ARMS: rec[f'{a}_{sc}']=r[a]
        rec['cite_spans']=len(R.spans(scope['P'],cp)); per_pair.append(rec)
    dec[o]={'n_pos':len(pos),'n_neg_pool':len(pool),'n_neg':len(draw)}
# ---- metrics
def dlevel(arm,sc,rowset):
    k=sum(1 for o in rowset if any(p[f'{arm}_{sc}'] for p in per_pair if p['row']==o and p['kind']=='POS')); return k,len(rowset)
ok_rows=[o for o in rows if o not in missing]
res={'rows':rows,'missing_text':missing,'coverage_CAP':len(ok_rows),'opinion_types':types}
for sc in 'PAB':
    for a in ARMS:
        k,n=dlevel(a,sc,ok_rows); res[f'recall_{a}_{sc}']={'k':k,'n':n,'p':round(k/n,4) if n else None,'wilson95':wilson(k,n)}
negs=[p for p in per_pair if p['kind']=='NEG']; poss=[p for p in per_pair if p['kind']=='POS']
rngb=np.random.default_rng(20261210); clus=sorted({p['row'] for p in negs})
for a in ARMS:
    k=sum(p[f'{a}_P'] for p in negs); n=len(negs)
    bs=[]
    for _ in range(2000):
        s=rngb.choice(clus,len(clus),replace=True); num=den=0
        for o in s:
            g=[p for p in negs if p['row']==o]; num+=sum(p[f'{a}_P'] for p in g); den+=len(g)
        bs.append(num/den if den else 0)
    res[f'FPR_{a}_P']={'k':int(k),'n':n,'p':round(k/n,4) if n else None,'boot95':[round(float(np.percentile(bs,2.5)),4),round(float(np.percentile(bs,97.5)),4)]}
    k2=sum(p[f'{a}_P'] for p in poss); res[f'pairrecall_{a}_P']={'k':int(k2),'n':len(poss)}
res['FPR_R1_by_span_type']={t:{'k':sum(p['R1_P'] for p in negs if p['span_type']==t),'n':sum(1 for p in negs if p['span_type']==t)} for t in sorted({p['span_type'] for p in negs})}
res['neg_B0_found']=sum(p['B0_P'] for p in negs)
# H13 abandon-only detections and H14 exposed exclusion
ab=re.compile(r'\babandon(?:ed|s|ing)?\b',re.I)
res['exposed_in_pilot']=D['exposed_in_draw']
for a in ('R1',):
    rs=[o for o in ok_rows if o not in D['exposed_in_draw']]; k,n=dlevel(a,'P',rs); res['recall_R1_P_excl_exposed']={'k':k,'n':n,'wilson95':wilson(k,n)}
res['dec']=dec
json.dump(res,open(PD+'pilot_results.json','w'),indent=1)
with open(PD+'pilot_pairs.tsv','w',newline='') as f:
    keys=sorted({k for p in per_pair for k in p}); w=csv.DictWriter(f,fieldnames=keys,delimiter='\t'); w.writeheader(); [w.writerow(p) for p in per_pair]
print('coverage',len(ok_rows),'/',len(rows),'missing',missing,'types',types)
for k in ('recall_B0_P','recall_R1_P','recall_R2_P','recall_R3_P','recall_R1_cite_only_P','recall_R1_A','recall_R1_B','FPR_R1_P','FPR_R2_P','FPR_R3_P','FPR_B0_P','recall_R1_P_excl_exposed','FPR_R1_by_span_type','neg_B0_found'):
    print(k,res[k])
print('pos pairs',len(poss),'neg pairs',len(negs))
