"""M3-13 full-run decide() and registered helper statistics.
Spec: PREREG_M3_13.md 7e00ef83 (sections C, E, F, H, J) + AMENDMENTS.md b02557df (AM1-AM8, esp. AM8.1 M1, AM8.2 M2, m5-m9, AM2, AM4, AM6.2).
Pure functions: no file I/O, no opinion text, no rule outcomes are read here. Callers pass counts.
Frozen files are not edited. Nothing in this module changes a registered line, term, margin or label."""
import math
from math import comb
import numpy as np

SEED = 20261210            # registered bootstrap seed (AM8 m7a); always passed explicitly
B_DEFAULT = 2000           # registered bootstrap replicates
N_PRIMARY = 221
N_OVERRULED = 272
COVERAGE_MIN = 210
B0_MIN = 0.95
UNRESOLVED_MAX = 0.10
FPR_GATE = 0.10
MATCH_GAP = 0.10
Z = 1.959963984540054
PILOT_ROWS = frozenset([20, 22, 26, 36, 37, 41, 48, 49, 52, 53, 57, 59, 101, 146, 149, 165, 167, 169, 200, 201, 202, 209, 210, 216, 234])  # pilot/PILOT_DRAW.json 61a2ea65

# ---------------------------------------------------------------- proportions
def wilson(k, n, z=Z):
    """Wilson 95% interval (lo, hi); identical formula to power/oc_decide.py."""
    if n <= 0: return (float('nan'), float('nan'))
    ph = k / n; d = 1 + z * z / n; c = (ph + z * z / (2 * n)) / d
    h = z * math.sqrt(ph * (1 - ph) / n + z * z / (4 * n * n)) / d
    return (c - h, c + h)

def f3_call(k, n):
    """Registered recall call F3 (PREREG F.3): KILL if Wilson L >= 0.85; GO if Wilson U < 0.85 and p^ <= 0.75; else INCONCLUSIVE."""
    if n <= 0: return 'INCONCLUSIVE'
    lo, hi = wilson(k, n); ph = k / n
    if lo >= 0.85: return 'KILL'
    if hi < 0.85 and ph <= 0.75: return 'GO'
    return 'INCONCLUSIVE'

# ---------------------------------------------------------------- bootstrap (seed explicit)
def cluster_bootstrap_ci(clusters, B=B_DEFAULT, seed=SEED, alpha=0.05):
    """Percentile bootstrap over decision clusters. clusters: list of (numerator, denominator) per decision.
    Returns dict(estimate, lo, hi, B, seed). Used for FPR (PREREG E) and pair-level recall (AM8 m5/m7b)."""
    assert seed is not None
    cl = np.asarray(clusters, dtype=float)
    if cl.size == 0: raise ValueError('cluster_bootstrap_ci: no clusters')
    m = len(cl)
    est = cl[:, 0].sum() / cl[:, 1].sum() if m and cl[:, 1].sum() > 0 else float('nan')
    rng = np.random.default_rng(seed); draws = []
    for _ in range(B):
        s = cl[rng.integers(0, m, m)]; den = s[:, 1].sum()
        draws.append(s[:, 0].sum() / den if den > 0 else np.nan)
    lo, hi = np.nanpercentile(draws, [100 * alpha / 2, 100 * (1 - alpha / 2)])
    return dict(estimate=float(est), lo=float(lo), hi=float(hi), B=B, seed=seed)

def fpr(flag_by_cluster, B=B_DEFAULT, seed=SEED):
    """flag_by_cluster: list of lists of 0/1 flags (negative pairs grouped by decision)."""
    return cluster_bootstrap_ci([(sum(g), len(g)) for g in flag_by_cluster], B=B, seed=seed)

def pair_level_recall_ci(pair_hits_by_decision, B=B_DEFAULT, seed=SEED):
    """AM8 m5: pair-level recall = detected positive pairs / all positive pairs of rows with text; CI = decision-cluster percentile bootstrap."""
    return cluster_bootstrap_ci([(sum(g), len(g)) for g in pair_hits_by_decision], B=B, seed=seed)

# ---------------------------------------------------------------- paired tests (R1 vs LLM, descriptive)
def mcnemar_exact(b, c):
    """Two-sided exact McNemar p: binomial test on the b+c discordant pairs, p=1/2. b, c = discordant counts."""
    n = b + c
    if n == 0: return 1.0
    k = min(b, c)
    p = 2.0 * sum(comb(n, i) for i in range(k + 1)) / 2 ** n
    return float(min(1.0, p))

def newcombe_unpaired_diff(k1, n1, k2, n2, z=Z):
    """Newcombe (1998) method 10 CI for p1 - p2, independent samples (square-and-add of Wilson limits)."""
    if n1 <= 0 or n2 <= 0: raise ValueError('newcombe_unpaired_diff: n must be > 0')
    l1, u1 = wilson(k1, n1, z); l2, u2 = wilson(k2, n2, z)
    p1, p2 = k1 / n1, k2 / n2; d = p1 - p2
    return (d - math.sqrt((p1 - l1) ** 2 + (u2 - p2) ** 2), d + math.sqrt((u1 - p1) ** 2 + (p2 - l2) ** 2))

def newcombe_paired_diff(a, b, c, d, z=Z):
    """Newcombe (1998) method 10 paired CI for p1 - p2.
    Table: a = both positive, b = arm1 positive & arm2 negative, c = arm1 negative & arm2 positive, d = both negative."""
    n = a + b + c + d
    if n <= 0: raise ValueError('newcombe_paired_diff: empty table')
    p1 = (a + b) / n; p2 = (a + c) / n
    l1, u1 = wilson(a + b, n, z); l2, u2 = wilson(a + c, n, z)
    den = (a + b) * (c + d) * (a + c) * (b + d)
    if den == 0: phi = 0.0
    else:
        num = a * d - b * c
        # Newcombe (1998) section 4, method 10: continuity-corrected only when ad - bc > n/2; 0 when 0 <= ad - bc <= n/2;
        # uncorrected and NEGATIVE when ad - bc < 0 (MJ4 fix).
        num = num - n / 2 if num > n / 2 else (0.0 if num >= 0 else num)
        phi = num / math.sqrt(den)
    diff = p1 - p2
    lo = diff - math.sqrt(max(0.0, (p1 - l1) ** 2 - 2 * phi * (p1 - l1) * (u2 - p2) + (u2 - p2) ** 2))
    hi = diff + math.sqrt(max(0.0, (u1 - p1) ** 2 - 2 * phi * (u1 - p1) * (p2 - l2) + (p2 - l2) ** 2))
    return (lo, hi)

# ---------------------------------------------------------------- subset differences (AM2, AM8 m9)
def subset_difference(k1, n1, k2, n2, gap=MATCH_GAP):
    """Disjoint subsets: unpooled two-proportion (Newcombe independent) 95% CI, and the 'match-sensitive' wording label
    based ONLY on the point-estimate gap > 0.10 (the CI is reported alongside and does not change the label)."""
    p1 = k1 / n1 if n1 else float('nan'); p2 = k2 / n2 if n2 else float('nan')
    ci = newcombe_unpaired_diff(k1, n1, k2, n2) if n1 and n2 else (float('nan'), float('nan'))
    dgap = abs(p1 - p2)
    return dict(p1=p1, p2=p2, diff=p1 - p2, ci95=ci, gap=dgap, match_sensitive=bool(dgap > gap), ci_method='unpooled two-proportion (Newcombe method 10, independent)')

# ---------------------------------------------------------------- adjudication (AM6.2, AM8 m8, AM8.2)
ADJ_TRUE, ADJ_FALSE, ADJ_UNRES = 'true', 'false_positive', 'unresolved'

def adjudicate(scout, analyst=None):
    """AM6.2 governs over frozen PREREG J11: Critic never breaks ties. Disagreement, 'unsure', or no code => unresolved.
    Aliases (MJ3): true = true / true overruling / true_overruling / overruled / overruled_by_this_decision / TRUE_OVERRULING / boolean True;
    false positive = false_positive / false positive / FALSE_POSITIVE / not / not overruled / boolean False.
    Only 'unsure', '' and None mean unresolved; any other unrecognised value raises ValueError (no silent fall-open)."""
    def one(v):
        if v is None: return ADJ_UNRES
        if isinstance(v, bool): return ADJ_TRUE if v else ADJ_FALSE
        t = str(v).strip().lower().replace('-', '_')
        if t in ('', 'unsure'): return ADJ_UNRES
        if t in ('true', 'true overruling', 'true_overruling', 'overruled', 'overruled_by_this_decision'): return ADJ_TRUE
        if t in ('false_positive', 'false positive', 'not', 'not overruled'): return ADJ_FALSE
        raise ValueError('unrecognised adjudication label: %r' % (v,))
    a1 = one(scout)
    if analyst is None: return a1
    a2 = one(analyst)
    if ADJ_UNRES in (a1, a2): return ADJ_UNRES
    return a1 if a1 == a2 else ADJ_UNRES

def cohen_kappa(x, y, B=B_DEFAULT, seed=SEED):
    """Raw agreement + Cohen's kappa with percentile bootstrap CI over adjudicated pairs (seed explicit).
    If kappa is undefined (expected agreement = 1, i.e. both coders constant on one category) -> 'degenerate', raw agreement only.
    m6: bootstrap replicates in which kappa is undefined are NOT dropped silently: they are counted in 'degenerate_replicates';
    if any occur the CI is computed over the defined replicates only and labelled 'CI conditional on defined replicates'.
    Both coders constant but on DIFFERENT categories gives kappa 0 with label 'defined'."""
    x = list(x); y = list(y); n = len(x); assert n == len(y) and n > 0
    def kap(xx, yy):
        m = len(xx); po = sum(a == b for a, b in zip(xx, yy)) / m
        cats = set(xx) | set(yy)
        pe = sum((xx.count(c) / m) * (yy.count(c) / m) for c in cats)
        return po, (None if abs(1 - pe) < 1e-12 else (po - pe) / (1 - pe))
    po, k = kap(x, y)
    out = dict(n=n, raw_agreement=po, seed=seed, B=B)
    if k is None:
        out.update(kappa=None, kappa_ci95=None, label='degenerate'); return out
    rng = np.random.default_rng(seed); ks = []
    for _ in range(B):
        idx = rng.integers(0, n, n); _, kk = kap([x[i] for i in idx], [y[i] for i in idx])
        if kk is not None: ks.append(kk)
    nd = B - len(ks)
    ci = tuple(float(v) for v in np.percentile(ks, [2.5, 97.5])) if ks else (None, None)
    out.update(kappa=float(k), kappa_ci95=ci, label='defined', degenerate_replicates=nd,
               degenerate_replicate_share=nd / B if B else None,
               ci_note=('CI conditional on defined replicates' if nd else 'all replicates defined')); return out

def corrected_fpr_bounds(flags, B=B_DEFAULT, seed=SEED):
    """AM8.2. flags: list of dicts {row, flag(0/1), adj} for ALL negative pairs.
    adj values: a label understood by adjudicate() ('true', 'false_positive', ...), 'unresolved', or None / missing = no code.
    MJ2: a flagged negative with adj None / missing / 'unresolved' is UNRESOLVED ("no code" per AM8.2): dropped from the numerator of the
    lower bound and kept in the upper bound. Denominator = all negative pairs (unchanged). Nothing is moved into the positives.
    Reports n_unadjudicated (flagged, no code) separately from n_coded_unresolved (flagged, coded unresolved/unsure/disagreement)."""
    rows = sorted({f['row'] for f in flags})
    def status(f):
        a = f.get('adj')
        if a is None or (isinstance(a, str) and a.strip() == ''): return 'none'
        if isinstance(a, str) and a.strip().lower() == ADJ_UNRES: return ADJ_UNRES
        return adjudicate(a)
    st = {id(f): status(f) for f in flags}
    unres = lambda f: st[id(f)] in ('none', ADJ_UNRES)
    def clusters(keep):
        return [(sum(1 for f in flags if f['row'] == r and f['flag'] and keep(f)), sum(1 for f in flags if f['row'] == r)) for r in rows]
    raw = cluster_bootstrap_ci(clusters(lambda f: True), B, seed)
    lo = cluster_bootstrap_ci(clusters(lambda f: not (st[id(f)] == ADJ_TRUE or unres(f))), B, seed)
    hi = cluster_bootstrap_ci(clusters(lambda f: st[id(f)] != ADJ_TRUE), B, seed)
    cnt = lambda keep: sum(1 for f in flags if f['flag'] and keep(f))
    return dict(n_neg=len(flags), raw_k=cnt(lambda f: True), raw=raw,
                lower_k=cnt(lambda f: not (st[id(f)] == ADJ_TRUE or unres(f))), lower=lo,
                upper_k=cnt(lambda f: st[id(f)] != ADJ_TRUE), upper=hi,
                adjudicated_true=cnt(lambda f: st[id(f)] == ADJ_TRUE),
                unresolved=cnt(unres), n_unadjudicated=cnt(lambda f: st[id(f)] == 'none'),
                n_coded_unresolved=cnt(lambda f: st[id(f)] == ADJ_UNRES),
                note='adjudicated-true negatives are list omissions, reported, never moved into positives (PREREG E); flagged negatives with no code count as unresolved')

def kill_sublabel(fpr_hi):
    return 'rules adequate $0 first pass' if fpr_hi <= FPR_GATE else 'high recall, FPR above the gate line'

# ---------------------------------------------------------------- inherited defects (reported as registered; no ad-hoc exclusion)
def f4_counts(row_hits):
    """m2: F4 counts from per-row R1 hits. row_hits: dict row -> bool for every primary row WITH text.
    Returns (f4_k, f4_n): detected rows and rows among rows with text, excluding the 25 pilot rows (PILOT_ROWS)."""
    keep = {r: bool(h) for r, h in row_hits.items() if r not in PILOT_ROWS}
    return sum(keep.values()), len(keep)

INHERITED_DEFECTS = [
    dict(id='row169_mislink', text='Row 169: the linkage chose Leeds & Catlin No. 1 (213 U.S. 301) where the table lists No. 2 (213 U.S. 325); found by Scout in the pilot; B0 cannot see it. AM7 spent the one linkage rerun: no fix.',
         handling='kept in the primary as registered; no exclusion; reported as a disclosed linkage defect',
         provenance='Not in PREREG 7e00ef83 or AMENDMENTS b02557df. Source: pilot adjudication by Scout, recorded in PILOT_M3_13.md (final, 66f0b15c) and pilot/pilot_final.json (d7f023a5).'),
    dict(id='short_name_span_defect', text='Generic short-name span defect on 7 pilot positive pairs (items 14, 25, 26, 36, 37, 41, 60): the linkage short name did not match how the opinion names the case; it can only remove spans.',
         handling='kept as registered; no exclusion; reported as a disclosed span defect (R1_cite_only sensitivity is registered separately)',
         provenance='Not in PREREG 7e00ef83 or AMENDMENTS b02557df. Source: pilot adjudication by Scout, recorded in PILOT_M3_13.md (final, 66f0b15c).'),
]

# ---------------------------------------------------------------- decide() (AM8.1)
def decide(T, B0, k, U, f4_k, f4_n, fpr_raw_hi=None, fpr_bounds=None, subsets=None, scopeA=None, scopeB=None,
           missing_rows=None, cl_bulk_covers_row46=None, n_overruled=N_OVERRULED):
    """Ordered full-run decision function. Returns exactly one terminal label plus wording flags.
    T: primary rows with usable text (after the one AM6 CL-bulk attempt); B0: decision-level B0 recall on rows with text (None if undefined);
    k: R1-detected rows among the T rows with text; U: unresolved overruled components (of n_overruled);
    f4_k, f4_n: R1 detected rows and rows among rows with text excluding the 25 pilot rows (see f4_counts);
    fpr_raw_hi: upper end of the raw R1 FPR cluster-bootstrap CI; fpr_bounds: output of corrected_fpr_bounds (optional);
    subsets: dict name -> (k1,n1,k2,n2); scopeA/scopeB: recalls to print beside GO.
    Output: 'terminal' is the AM8.1 terminal label WITHOUT wording flags; 'recorded_call' adds the 'missingness-sensitive' wording (m8).
    GO/KILL labels are attached only when the recorded call equals the F3 call (MJ1)."""
    missing_rows = list(missing_rows or [])
    # ---- m1 input validation
    if not (isinstance(T, int) and 0 <= T <= N_PRIMARY): raise ValueError('T must be an integer in 0..221')
    if not (isinstance(k, int) and 0 <= k <= T): raise ValueError('k must satisfy 0 <= k <= T')
    if not (isinstance(f4_n, int) and isinstance(f4_k, int) and 0 <= f4_k <= f4_n <= T): raise ValueError('F4 counts must satisfy 0 <= f4_k <= f4_n <= T')
    if f4_n < T - len(PILOT_ROWS): raise ValueError('f4_n must be >= T - 25 (at most 25 pilot rows are removed)')
    if len(missing_rows) != N_PRIMARY - T: raise ValueError('len(missing_rows) must equal 221 - T')
    if len(set(missing_rows)) != len(missing_rows): raise ValueError('missing_rows has duplicates')
    if not (isinstance(U, int) and 0 <= U <= n_overruled): raise ValueError('U must satisfy 0 <= U <= n_overruled')
    if B0 is not None and not (0 <= B0 <= 1): raise ValueError('B0 must be in [0, 1] or None')
    if 46 in missing_rows and cl_bulk_covers_row46 is None:
        raise ValueError('row 46 is missing: cl_bulk_covers_row46 must be given (True/False) (AM8 m6)')
    out = dict(T=T, B0=B0, k=k, U=U, missing_rows=missing_rows, flags=[], notes=[], inherited_defects=INHERITED_DEFECTS,
               seed=SEED, B_default=B_DEFAULT, labels=[])
    if 46 in missing_rows:
        out['notes'].append('row 46 (United States v. Dixon) missing text: CL bulk covers it = %s; it enters the missing-text bounds' % cl_bulk_covers_row46)
    out['notes'].append("terminal = AM8.1 label without wording flags; recorded_call adds the 'missingness-sensitive' wording (m8)")
    # 1 coverage
    if T < COVERAGE_MIN:
        out.update(terminal='INCONCLUSIVE(coverage)', recorded_call='INCONCLUSIVE(coverage)'); return out
    # 2 linkage B0
    if B0 is None or B0 < B0_MIN:
        out.update(terminal='KILL(linkage)', recorded_call='KILL(linkage)', reason='B0 < 0.95 (or undefined); one linkage rerun spent (AM7); no recall claim'); return out
    # 3 unresolved
    if U / n_overruled > UNRESOLVED_MAX:
        out.update(terminal='KILL(linkage)', recorded_call='KILL(linkage)', reason='unresolved overruled components > 10%'); return out
    # 4 F3
    c3 = f3_call(k, T); out['f3_call'] = c3; out['recall'] = dict(k=k, n=T, p=k / T, wilson95=wilson(k, T))
    f3_labels = []; f3_extra = {}
    if c3 == 'KILL':
        if fpr_raw_hi is None: raise ValueError('KILL needs the raw R1 FPR CI upper bound (AM8.2)')
        if fpr_bounds is not None and abs(fpr_bounds['raw']['hi'] - fpr_raw_hi) > 1e-12:
            raise ValueError('fpr_raw_hi does not equal corrected_fpr_bounds()[\'raw\'][\'hi\'] (m7)')
        sub = kill_sublabel(fpr_raw_hi); f3_extra['kill_sublabel_raw'] = sub; f3_labels.append(sub)
        if fpr_bounds is not None:
            subs = {b: kill_sublabel(fpr_bounds[b]['hi']) for b in ('lower', 'upper')}
            f3_extra['kill_sublabel_corrected'] = subs
            if any(v != sub for v in subs.values()): f3_extra['adj_flag'] = True
        else:
            f3_extra['no_bounds_note'] = 'corrected FPR bounds not supplied; adjudication-sensitivity not assessed'
    if c3 == 'GO':
        f3_labels.append('recall point estimate <= 0.75 (Wilson upper bound < 0.85)')
        if k / T <= 0.70: f3_labels.append('LLM-or-manual zone')
        f3_labels.append('under majority-opinion scope'); f3_extra['scopeA'] = scopeA; f3_extra['scopeB'] = scopeB
    # 5 F4
    c4 = f3_call(f4_k, f4_n); out['f4_call'] = c4; out['f4'] = dict(k=f4_k, n=f4_n)
    pilot_sens = c4 != c3
    recorded = 'INCONCLUSIVE (pilot-sensitive)' if pilot_sens else c3
    terminal = recorded
    # MJ1: GO/KILL labels and the KILL sub-label / adjudication wording attach only if F4 agrees with F3
    if not pilot_sens:
        out['labels'] = f3_labels
        if 'kill_sublabel_raw' in f3_extra: out['kill_sublabel_raw'] = f3_extra['kill_sublabel_raw']
        if 'kill_sublabel_corrected' in f3_extra: out['kill_sublabel_corrected'] = f3_extra['kill_sublabel_corrected']
        if f3_extra.get('adj_flag'): out['flags'].append('adjudication-sensitive')
        if 'no_bounds_note' in f3_extra: out['notes'].append(f3_extra['no_bounds_note'])
        if 'scopeA' in f3_extra: out['scopeA'] = f3_extra['scopeA']; out['scopeB'] = f3_extra['scopeB']
    elif f3_labels or f3_extra:
        out['f3_only_labels'] = f3_labels
        out['notes'].append('F3 call %s was downgraded by F4 to INCONCLUSIVE (pilot-sensitive); F3-only wording kept in f3_only_labels and not attached to the recorded call' % c3)
    # 6 missing-text bounds (F3 thresholds; step-4 comparison)
    m = N_PRIMARY - T
    lo_b = f3_call(k, N_PRIMARY); hi_b = f3_call(k + m, N_PRIMARY)
    out['missing_bounds'] = dict(missing=m, all_miss=dict(k=k, n=N_PRIMARY, call=lo_b, wilson95=wilson(k, N_PRIMARY)),
                                 all_hit=dict(k=k + m, n=N_PRIMARY, call=hi_b, wilson95=wilson(k + m, N_PRIMARY)))
    miss_sens = (lo_b != c3) or (hi_b != c3)
    if miss_sens:
        out['flags'].append('missingness-sensitive')
        recorded = 'INCONCLUSIVE (pilot-sensitive; missingness-sensitive)' if pilot_sens else recorded + ' [missingness-sensitive]'
    # 7 labels only
    if subsets:
        out['subsets'] = {}
        for nm, (a, b, c, d) in subsets.items():
            sd = subset_difference(a, b, c, d); out['subsets'][nm] = sd
            if sd['match_sensitive']: out['flags'].append('match-sensitive (%s)' % nm)
    out.update(terminal=terminal, recorded_call=recorded)
    return out
