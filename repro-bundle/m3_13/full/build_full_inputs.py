"""M3-13 full-run INPUT builder. Builds the 221-row positive pairs + seeded same-opinion negatives (5 per row, default_rng(20261210+Order), as in pilot/run_pilot.py),
LLM prompt fields (frozen windows rule), and the AM8 gates (coverage, B0, unresolved, era missingness, row 46). Uses ONLY R.spans/normalise (B0 = any span).
It does NOT call evaluate_pair and so computes NO R1/R2/R3 outcome. Output: full_pairs.jsonl, GATES_FULL.json, FULL_MANIFEST.json."""
import json,re,sys,os,hashlib,csv,math
import numpy as np
sys.path.insert(0,'/workspace/lab/projects/m3_13/rules'); import rules_m3_13 as R
B='/workspace/lab/projects/m3_13/'; F=B+'full/'
L=json.load(open(B+'linkage/LINKAGE_FINAL.json')); CAPM={c['id']:c for c in json.load(open(B+'linkage/cap_meta_us.json'))}
P=json.load(open(B+'linkage/table_parsed.json')); PO={p['order']:p for p in P}
orders=sorted(p['order'] for p in P if p['overruling_year']<=2014); assert len(orders)==221
src=open(B+'pilot/run_pilot.py').read()
exec(src.split('# ---- short_name')[1].split('# ---- Stage 1')[0].split('\n',1)[1])   # short_name, pats_from_cites, generic_cite_pat, wilson (identical code to the pilot)
EXPOSED={33,36,65,75,82}
tmpl=open(B+'rules/llm_prompt_m3_13.txt').read(); usr_t=tmpl.split('USER:')[1].strip()
def passages_for(txt,sp):
    wins=[]
    for a,b in sp:
        s,e=max(0,a-600),min(len(txt),b+600)
        if wins and s<=wins[-1][1]: wins[-1][1]=max(wins[-1][1],e)
        else: wins.append([s,e])
    out=''
    for i,(s,e) in enumerate(wins,1):
        out+=f'[{i}] '+txt[s:e]+'\n'
        if len(out)>=3000: break
    return out[:3000]
items=[]; missing=[]; rows_info={}
for o in orders:
    fn=F+f'texts/{o}.json'
    if not os.path.exists(fn): missing.append(o); continue
    J=json.load(open(fn)); ops=J['casebody'].get('opinions',[])
    prim=[i for i,op in enumerate(ops) if not re.search('dissent|concurr',str(op.get('type') or ''),re.I)]
    txt=R.normalise(' '.join(ops[i]['text'] for i in prim))
    if not txt.strip(): missing.append(o); continue
    ov=[c for c in L if c['row']==o and c['comp']=='OVERRULING'][0]
    pos=[c for c in L if c['row']==o and c['comp'].startswith('OVERRULED')]
    listed={c['cap_id'] for c in pos if c['cap_id']}; own=J['id']
    base=dict(OVERRULING_NAME=ov['cap_abbr'],OVERRULING_CITE=ov['cite'] or '',OVERRULING_YEAR=ov['year'])
    rows_info[o]={'n_pos':len(pos)}
    for c in pos:
        cp=pats_from_cites(c['cap_cites']) if c['cap_id'] else []
        if not c['cap_id'] and c['cite']:
            m=re.match(r'(\d+) U.S. (\d+)',c['cite']); cp=R.cite_patterns(m.group(1),m.group(2)) if m else []
        npat=R.name_pattern(c['short_name']) if c['short_name'] else None
        sp=R.spans(txt,list(cp)+([npat] if npat else []))
        cname=c['cap_abbr'] or c['name']; ccite=(c['cap_cites'] or [c['cite'] or ''])[0] if c['cap_id'] else (c['cite'] or '')
        items.append(dict(id=f'{o}-POS-{c["comp"]}',row=o,kind='POS',tier=0,rank=0,cap_id=c['cap_id'],comp=c['comp'],n_spans=len(sp),B0=bool(sp),exposed=o in EXPOSED,
            fields=dict(base,CITED_NAME=cname,CITED_CITE=ccite,PASSAGES=passages_for(txt,sp))))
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
    rows_info[o]['n_neg']=len(draw)
    for rk,cid in enumerate(draw,1):
        ct=cands[cid]; cite=ct.get('cite') or ''
        cp=pats_from_cites([cite]) or ([generic_cite_pat(cite)] if cite.strip() else [])
        meta=CAPM.get(cid); sn=short_name(meta['abbr']) if meta else None; npat=R.name_pattern(sn) if sn else None
        sp=R.spans(txt,list(cp)+([npat] if npat else []))
        items.append(dict(id=f'{o}-NEG-{cid}',row=o,kind='NEG',tier=1 if rk<=2 else 2,rank=rk,cap_id=cid,comp='NEG',n_spans=len(sp),B0=bool(sp),exposed=o in EXPOSED,
            fields=dict(base,CITED_NAME=(meta['abbr'] if meta else ''),CITED_CITE=((meta.get('cites') or [''])[0] if meta else cite),PASSAGES=passages_for(txt,sp))))
for it in items:
    it['prompt_user']=usr_t.format(**it['fields']); it['prompt_chars']=len(it['prompt_user'])
# ---- gates (AM8): coverage, B0 decision-level, unresolved, era missingness, row 46
T=len(orders)-len(missing)
posrows=sorted({it['row'] for it in items if it['kind']=='POS'})
b0k=sum(1 for o in posrows if any(it['B0'] for it in items if it['row']==o and it['kind']=='POS'))
b0_miss=[o for o in posrows if not any(it['B0'] for it in items if it['row']==o and it['kind']=='POS')]
U=sum(1 for c in L if c['comp'].startswith('OVERRULED') and not c['cap_id']); NOV=sum(1 for c in L if c['comp'].startswith('OVERRULED'))
era=lambda o:'<=1937' if PO[o]['overruling_year']<=1937 else '1938-2014'
G=dict(T=T,n_primary=221,coverage_gate_T_ge_210=T>=210,missing_rows=missing,missing_by_era={e:sum(1 for o in missing if era(o)==e) for e in ('<=1937','1938-2014')},
  row46_in_missing=46 in missing,row46_note='Row 46 (United States v. Dixon, 509 U.S. 688) has no CAP record. The AM6 CourtListener-bulk attempt is triggered only if T<210; here T>=210, so it was NOT attempted, and row 46 has no text and enters the AM8 missing-text bounds (m6).',
  B0_decision_level=dict(k=b0k,n=len(posrows),p=round(b0k/len(posrows),4),wilson95=wilson(b0k,len(posrows)),gate_ge_0_95=b0k/len(posrows)>=0.95,rows_without_B0_hit=b0_miss),
  unresolved_overruled_components=dict(U=U,of=NOV,share=round(U/NOV,4),gate_le_10pct=U/NOV<=0.10),
  n_pos_pairs=sum(1 for i in items if i['kind']=='POS'),n_neg_pairs=sum(1 for i in items if i['kind']=='NEG'),
  neg_by_tier={t:sum(1 for i in items if i['kind']=='NEG' and i['tier']==t) for t in (1,2)},
  pos_pairs_zero_spans=sum(1 for i in items if i['kind']=='POS' and not i['B0']),neg_pairs_zero_spans=sum(1 for i in items if i['kind']=='NEG' and not i['B0']),
  note='No R1/R2/R3/R1_cite_only outcome was computed or printed (only R.spans/R.normalise). B0 = any span, as registered.')
G['gates_pass']=bool(G['coverage_gate_T_ge_210'] and G['B0_decision_level']['gate_ge_0_95'] and G['unresolved_overruled_components']['gate_le_10pct'])
# ---- time projection: seconds per prompt character pooled from the 10 pilot throughput pairs (conservative: includes the 104.9 s outlier)
pp=list(csv.DictReader(open(B+'pilot/pilot_pairs.tsv'),delimiter='\t'))
rg=np.random.default_rng(20261210); ps=[p for p in pp if p['kind']=='POS']; ng=[p for p in pp if p['kind']=='NEG']
sel=[ps[i] for i in sorted(rg.choice(len(ps),5,replace=False))]+[ng[i] for i in sorted(rg.choice(len(ng),5,replace=False))]
secs=[float(re.search(r'secs ([\d.]+)',l).group(1)) for l in open(B+'pilot/llm_throughput.log') if l.startswith('pair')]
chars=[]
for p in sel:
    cid=int(p['cap_id']); k=[i for i in items if i['row']==int(p['row']) and i['cap_id']==cid and i['kind']==p['kind']]
    chars.append(k[0]['prompt_chars'] if k else None)
assert None not in chars and len(secs)==10
spc=sum(secs)/sum(chars); fixed=0.0
for it in items: it['est_secs']=round(spc*it['prompt_chars'],1)
est_all=sum(i['est_secs'] for i in items)/3600; est_t01=sum(i['est_secs'] for i in items if i['tier']<=1)/3600
G['projection']=dict(sec_per_prompt_char=round(spc,5),pilot_mean_secs=round(sum(secs)/10,1),est_hours_all_pairs=round(est_all,2),est_hours_positives_plus_first2_negs=round(est_t01,2),fallback_if_over_16h='PREREG §L',n_items_all=len(items))
json.dump(G,open(F+'GATES_FULL.json','w'),indent=1)
# ordering: positives, then neg rank1-2 (tier1), then rank3-5 (tier2); deterministic
items.sort(key=lambda i:(i['tier'],i['row'],i['rank'],i['id']))
fb=est_all>16.0
with open(F+'full_pairs.jsonl','w') as f:
    for i,it in enumerate(items):
        if fb and it['tier']==2: continue
        it['seq']=i; f.write(json.dumps(it,sort_keys=True)+'\n')
G['fallback_applied']=fb
json.dump(G,open(F+'GATES_FULL.json','w'),indent=1)
print(json.dumps({k:G[k] for k in G if k!='missing_rows'},indent=1)); print('missing',missing)
