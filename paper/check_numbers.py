#!/usr/bin/env python3
"""check_numbers.py: map every numeric token in PAPER.md to a source file and line (or JSON key, or a
fetched external page), re-compute the headline counts and intervals independently from the frozen
pair-score table, and verify the Critic section-6 claim byte for byte.

Usage (from this directory): python3 check_numbers.py
Exit code 0 iff there are 0 misses and every other check passes. Writes NUMBER_LOCK.tsv and NUMBER_CHECK.md.
Reads frozen study files; never writes to them.
"""
from __future__ import annotations
import csv, hashlib, json, math, re, subprocess, sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
LAB = Path("/workspace/lab")
PM = LAB / "projects" / "m3_13"
PAPER = HERE / "PAPER.md"

# ---------------------------------------------------------------------------------------------
# The claim as given in the assignment (Lab Lead via Lead Innovator, 13 Dec 2026), copied verbatim.
TASK_CLAIM = ("On the Congress.gov list of SCOTUS overrulings through 2014 (220 of 221 with CAP text), the "
    "pre-registered R1 phrase rule, as implemented with unaudited linkage/span defects that can only lower recall, "
    "flagged the overruling in 122/220 (55.5%, 95% Wilson 48.8% to 61.9%) of majority-opinion texts at a raw 10.0% "
    "(7.8% to 12.7%) rate on same-opinion co-cited negatives, and recalled more than the one 7B open-LLM prompt "
    "tested (36.8% at 4.4% FPR); the registered GO means point estimate <= 0.75 for this implementation, not that "
    "phrase rules in general are insufficient.")

SOURCE_FILES = [  # (short name, path), searched in this order of priority
    ("RESULTS.md", PM / "RESULTS.md"),
    ("results_full.json", PM / "full" / "results_full.json"),
    ("CR_M3_13_STAGE2", LAB / "reviews" / "CR_M3_13_STAGE2_20261213.md"),
    ("PREREG_M3_13.md", PM / "PREREG_M3_13.md"),
    ("AMENDMENTS.md", PM / "AMENDMENTS.md"),
    ("PHRASE_RULES_M3_13.md", PM / "PHRASE_RULES_M3_13.md"),
    ("PILOT_M3_13.md", PM / "PILOT_M3_13.md"),
    ("SCOUT_REAUDIT_SUMMARY.md", PM / "audit" / "SCOUT_REAUDIT_SUMMARY.md"),
    ("H10_FULL_NEG_ADJUDICATION.md", PM / "audit" / "H10_FULL_NEG_ADJUDICATION.md"),
    ("H10_J11_SECOND_CODING.md", PM / "audit" / "H10_J11_SECOND_CODING.md"),
    ("CR_M3_13_H10_J11", LAB / "reviews" / "CR_M3_13_H10_J11_20261213.md"),
    ("COLDSTART_REPORT.md", PM / "release_bundle" / "COLDSTART_REPORT.md"),
    ("LINKAGE_FINAL.md", PM / "linkage" / "LINKAGE_FINAL.md"),
    ("SCOUT_AUDIT_SUMMARY.md", PM / "audit" / "SCOUT_AUDIT_SUMMARY.md"),
    ("GATES_FULL.json", PM / "full" / "GATES_FULL.json"),
    ("REPRO_BUILDS_20261126.md", LAB / "tools" / "offline" / "REPRO_BUILDS_20261126.md"),
    ("build.sh", HERE / "build.sh"),
]
RAW = HERE / "cite_check" / "raw"
# External facts (numbers that come from a cited page): token -> (raw file, regex that must match the page text)
EXTERNAL = [  # (sentence regex, token, raw file, page regex that must match, why)
    (r"2,400", "2,400", "reglab_overruling.body", r"2,400 sentences", "RegLab Overruling Dataset page"),
    (r"legal editors", "legal editors", "demir_html.body", r"teams of legal editors to analyze how cases are treated", "Demir and Canbaz full text (Introduction)"),
    (r"239 citations", "239", "arxiv_2605.body", r"239 real-world", "Demir and Canbaz abstract"),
    (r"79\.1%", "79.1%", "arxiv_2605.body", r"79\.1%", "Demir and Canbaz abstract"),
    (r"67\.7%", "67.7%", "arxiv_2605.body", r"67\.7%", "Demir and Canbaz abstract"),
    (r"162 legal-reasoning", "162", "abs_2308.11462.body", r"162 tasks", "LegalBench abstract"),
    (r"149 confirmed", "149", "flp_citator.body", r"149 confirmed overruled opinions", "FLP progress report"),
    (r"about 1,000 records", "1,000", "flp_citator.body", r"approximately 1,000 records", "FLP progress report"),
    (r"15:100", "15:100", "flp_citator.body", r"15:100", "FLP progress report"),
    (r"above 90%", "90%", "flp_citator.body", r"over 90% recall", "FLP progress report"),
    (r"above 90% and\s+above 80%", "80%", "flp_citator.body", r"F1 score exceeding 80%", "FLP progress report"),
    (r"Claude 3\.5 Sonnet", "3.5", "flp_citator.body", r"Claude 3\.5 Sonnet", "FLP progress report"),
    (r"May 2025 progress report", "2025", "flp_citator.body", r"May 1, 2025", "FLP progress report date"),
    (r"more than 6\.5 million", "6.5", "lil_cap.body", r"over 6\.5 million decisions", "CAP project page"),
    (r"since March 2024", "2024", "lil_transitions.body", r"March 26, 2024", "CAP transition post date"),
]

# ---------------------------------------------------------------------------------------------
def norm_line(s: str) -> str:
    s = s.replace("\u2212", "-").replace("\u2013", "-")
    s = re.sub(r"(?<=\d),(?=\d{3}\b)", "", s)
    return s

NUM_RE = re.compile(r"[-+]?\d+(?:\.\d+)?(?:[eE][-+]?\d+)?")

def load_sources():
    out = {}
    for name, path in SOURCE_FILES:
        lines = path.read_text(errors="replace").splitlines()
        out[name] = [(i + 1, l, norm_line(l)) for i, l in enumerate(lines)]
    return out

def json_leaves(obj, path=""):
    if isinstance(obj, dict):
        for k, v in obj.items():
            yield from json_leaves(v, f"{path}.{k}" if path else k)
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            yield from json_leaves(v, f"{path}[{i}]")
    elif isinstance(obj, (int, float)) and not isinstance(obj, bool):
        yield path, obj

def json_kn_nodes(obj, path=""):
    if isinstance(obj, dict):
        if "k" in obj and "n" in obj:
            yield path, obj["k"], obj["n"]
        if "raw_k" in obj:
            yield path, obj["raw_k"], obj.get("n_neg")
        for k, v in obj.items():
            yield from json_kn_nodes(v, f"{path}.{k}" if path else k)

# ---------------------------------------------------------------------------------------------
# Paper tokenisation
MASKS = [  # (class, regex) applied in order to each text line; masked spans are recorded and not scanned as numbers
    ("LIST", re.compile(r"^\s*\d+\.(?=\s)")),
    ("REF", re.compile(r"\b(?:Table|Tables|Section|Sections|Figure|Appendix)\s+\d+(?:\.\d+)?")),
    ("CITE", re.compile(r"\[@[^\]]*\]")),
    ("URL", re.compile(r"https?://\S+")),
    ("HEXID", re.compile(r"\b(?=[0-9a-f]*[a-f])(?=[0-9a-f]*\d)[0-9a-f]{8,64}\b")),
    ("DECADE", re.compile(r"\b\d{4}s\b")),
    ("ENUM", re.compile(r"\(\d\)")),
    ("IDENT", re.compile(r"\b(?:Stage|STAGE)-\d\b|\bapache-2\.0\b|\b[A-Za-z][A-Za-z]*[0-9]+(?:[-_.][A-Za-z0-9]+)*\b|\b[0-9]+(?![eE][-+]?\d)[A-Za-z][A-Za-z0-9]*\b|\b[A-Za-z]+_[A-Za-z0-9_]*\d[A-Za-z0-9_]*\b|\bM3-13\b|\bQ4_K_M\b")),
    ("FILE", re.compile(r"`[^`]*`")),
]
TOK_RE = re.compile(r"(?<![\w.])(?:[-+](?=\d))?(?:\d+/\d+(?:,\d{3})+|\d+/\d+|\d+(?:,\d{3})+(?:\.\d+)?%?|\d+:\d+|\d+(?:\.\d+)?[eE][-+]?\d+|\d+\.\d+%?|\d+%?)(?![\w])")

def split_sentences(line: str):
    if line.lstrip().startswith("|"):
        return [line]
    parts = re.split(r"(?<=[.;:!?])\s+(?=[A-Z(\[`*\"])", line)
    return parts or [line]

def tokenise(text_lines):
    """Yield (lineno, token, sentence, mask_counts) over non-code, non-yaml-structure lines."""
    in_code = False
    toks, masked, code_lines = [], Counter(), 0
    for i, ln in enumerate(text_lines, 1):
        if ln.strip().startswith("```"):
            in_code = not in_code
            continue
        if in_code:
            code_lines += 1
            continue
        s = ln
        for cls, rx in MASKS:
            def sub(m, cls=cls):
                masked[cls] += 1
                return " " * len(m.group(0))
            if cls == "FILE":
                # keep numeric content of backticked text out of the scan, but record it
                s = rx.sub(sub, s)
            else:
                s = rx.sub(sub, s)
        for sent in split_sentences(s):
            for m in TOK_RE.finditer(sent):
                toks.append((i, m.group(0), sent.strip(), m.start(), ln))
    return toks, masked, code_lines

# ---------------------------------------------------------------------------------------------
def decimals_of(tok: str) -> int:
    t = tok.rstrip("%")
    if "e" in t.lower():
        return None
    return len(t.split(".")[1]) if "." in t else 0

def sigfigs_of(tok: str) -> int:
    m = re.match(r"[-+]?(\d+)(?:\.(\d+))?[eE]", tok)
    return len(m.group(1).lstrip("0") + (m.group(2) or "")) if m else 0

def num_equal(src: float, tok: str) -> bool:
    t = tok.rstrip("%")
    if re.search(r"[eE]", t):
        v = float(t); sf = max(1, sigfigs_of(t))
        if src == 0 or v == 0:
            return src == v
        return float(f"{src:.{sf - 1}e}") == float(f"{v:.{sf - 1}e}")
    d = decimals_of(t)
    return abs(round(src, d) - float(t)) < 1e-9

def is_distinctive(tok: str) -> bool:
    t = tok.replace(",", "")
    if "/" in t or ":" in t or re.search(r"[eE]", t):
        return True
    if "." in t.rstrip("%"):
        return decimals_of(t) >= 2
    v = t.rstrip("%")
    return v.isdigit() and int(v) >= 100 and not (1700 <= int(v) <= 2100 and "%" not in t)

def find_text_support(tok: str, sources, ctx_tokens):
    """Return list of (source name, lineno, matched_ctx_count) for source lines containing the token."""
    t = norm_line(tok)
    out = []
    pat = None
    if "/" in t or ":" in t:
        pat = re.compile(r"(?<![\d.])" + re.escape(t).replace(r"\/", r"\s*/\s*") + r"(?![\d])")
    for name, lines in sources.items():
        for no, raw, nl in lines:
            hit = False
            if pat is not None:
                hit = bool(pat.search(nl))
            else:
                for m in NUM_RE.finditer(nl):
                    s = m.group(0)
                    try:
                        sv = float(s)
                    except ValueError:
                        continue
                    if "%" in t:
                        if nl[m.end():m.end() + 1] == "%" and num_equal(sv, t) and decimals_of(s) >= decimals_of(t):
                            hit = True; break
                    else:
                        tt = t
                        if (tt.lstrip("+-")[:1].isdigit()) and num_equal(sv, tt) and (decimals_of(s) is None or decimals_of(tt) is None or decimals_of(s) >= decimals_of(tt)):
                            if tt.startswith("-") and not s.startswith("-"):
                                continue
                            if (not tt.startswith("-")) and s.startswith("-") and not tt.startswith("+"):
                                continue
                            hit = True; break
            if hit:
                ctx = sum(1 for c in ctx_tokens if c != tok and re.search(r"(?<![\d.])" + re.escape(norm_line(c).lstrip("+-")) + r"(?![\d])", nl))
                out.append((name, no, ctx))
    return out

def find_json_support(tok: str, leaves, kn_nodes):
    t = tok.replace(",", "")
    keys = []
    if "/" in t:
        a, b = (int(x) for x in t.split("/"))
        for p, k, n in kn_nodes:
            if k == a and n == b:
                keys.append(p)
        return keys[:3]
    pct = t.endswith("%")
    tv = t.rstrip("%")
    if ":" in tv:
        return []
    try:
        float(tv)
    except ValueError:
        return []
    for p, v in leaves:
        sv = v * 100 if pct else v
        if isinstance(v, float) and decimals_of(tv) is not None and num_equal(sv, tv + ("%" if pct else "")):
            keys.append(p)
        elif isinstance(v, int) and not pct and decimals_of(tv) == 0 and v == int(float(tv)):
            keys.append(p)
        elif isinstance(v, float) and re.search(r"[eE]", tv) and num_equal(sv, tv):
            keys.append(p)
        if len(keys) >= 3:
            break
    return keys

# ---------------------------------------------------------------------------------------------
# Manual rules for tokens that are not distinctive (small integers, one-decimal values, years) and for
# structural/derived numbers. Each rule: (regex on the sentence, token or None for any, source name, anchor regex
# that must exist in that source, note). The anchor line number is resolved at run time (never hard-coded).
def R(sent_rx, tok, src, anchor, note):
    return (re.compile(sent_rx), tok, src, re.compile(anchor), note)

RULES = []  # filled by rules_for_paper() below (kept in a separate block for readability)

def build_rules():
    from rules_paper import RULES as r  # noqa
    return r

# ---------------------------------------------------------------------------------------------
def wilson(k, n, z=1.959963984540054):
    p = k / n
    den = 1 + z * z / n
    c = (p + z * z / (2 * n)) / den
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return c - h, c + h

def mcnemar_exact(b, c):
    n = b + c
    if n == 0:
        return 1.0
    m = min(b, c)
    tail = sum(math.comb(n, i) for i in range(m + 1)) / 2 ** n
    return min(1.0, 2 * tail)

def newcombe10_paired(a, b, c, d):
    """a both, b only first, c only second, d neither. Returns (diff, lo, hi) for p1 - p2."""
    n = a + b + c + d
    p1, p2 = (a + b) / n, (a + c) / n
    l1, u1 = wilson(a + b, n); l2, u2 = wilson(a + c, n)
    A = (a + b) * (c + d) * (a + c) * (b + d)
    if A == 0:
        phi = 0.0
    else:
        C = a * d - b * c
        if C > n / 2:
            C -= n / 2
        elif C >= 0:
            C = 0
        phi = C / math.sqrt(A)
    lo = (p1 - p2) - math.sqrt((p1 - l1) ** 2 - 2 * phi * (p1 - l1) * (u2 - p2) + (u2 - p2) ** 2)
    hi = (p1 - p2) + math.sqrt((u1 - p1) ** 2 - 2 * phi * (u1 - p1) * (p2 - l2) + (p2 - l2) ** 2)
    return p1 - p2, lo, hi

def recompute(res):
    """Independent recomputation from pair_scores_full.tsv; compare with results_full.json. Returns rows."""
    rows = list(csv.DictReader(open(PM / "full" / "pair_scores_full.tsv"), delimiter="\t"))
    J = json.load(open(PM / "full" / "results_full.json"))
    out = []
    def b(x): return x == "True"
    pos = [r for r in rows if r["kind"] == "POS"]; neg = [r for r in rows if r["kind"] == "NEG"]
    out.append(("pairs", f"{len(pos)} POS + {len(neg)} NEG", f"{J['coverage']['n_pos_pairs']} + {J['coverage']['n_neg_pairs']}", len(pos) == J['coverage']['n_pos_pairs'] and len(neg) == J['coverage']['n_neg_pairs']))
    byrow = defaultdict(list)
    for r in pos:
        byrow[r["row"]].append(r)
    T = len(byrow)
    out.append(("rows with text", T, J["coverage"]["T"], T == J["coverage"]["T"]))
    arms = {"B0": "B0_P", "R1": "R1_P", "R2": "R2_P", "R3": "R3_P", "R1_cite_only": "R1_cite_only_P", "LLM": "LLM", "R1_noabandon": "R1_noabandon_P", "R1_A": "R1_A", "R1_B": "R1_B", "R2_A": "R2_A", "R3_A": "R3_A"}
    hit = {}
    for arm, col in arms.items():
        hit[arm] = {rw: any(b(r[col]) for r in rs) for rw, rs in byrow.items()}
        k = sum(hit[arm].values())
        j = J["decision_level"][arm]
        lo, hi = wilson(k, T)
        ok = (k == j["k"] and T == j["n"] and abs(lo - j["wilson95"][0]) < 6e-5 and abs(hi - j["wilson95"][1]) < 6e-5)
        out.append((f"decision-level {arm}", f"{k}/{T} Wilson [{lo:.4f}, {hi:.4f}]", f"{j['k']}/{j['n']} {j['wilson95']}", ok))
    for arm, col, jk in [("B0", "B0_P", "B0"), ("R1", "R1_P", "R1"), ("R2", "R2_P", "R2"), ("Lab_R3", "R3_P", "Lab_R3"), ("R1_cite_only", "R1_cite_only_P", "R1_cite_only"), ("LLM", "LLM", "LLM")]:
        k = sum(b(r[col]) for r in pos)
        j = J["pair_level"][jk]
        out.append((f"pair-level {arm}", f"{k}/{len(pos)}", f"{j['k']}/{j['n']}", k == j["k"] and len(pos) == j["n"]))
    for arm, col, jk in [("B0", "B0_P", "B0"), ("R1", "R1_P", "R1"), ("R2", "R2_P", "R2"), ("Lab_R3", "R3_P", "Lab_R3"), ("R1_cite_only", "R1_cite_only_P", "R1_cite_only"), ("LLM", "LLM", "LLM"), ("R1_noabandon", "R1_noabandon_P", "R1_noabandon")]:
        k = sum(b(r[col]) for r in neg)
        j = J["fpr_raw"][jk]
        out.append((f"FPR {arm}", f"{k}/{len(neg)}", f"{j['k']}/{j['n']}", k == j["k"] and len(neg) == j["n"]))
    for pair, (x, y) in {"R1_vs_R2": ("R1", "R2"), "R1_vs_Lab_R3": ("R1", "R3"), "R1_vs_LLM": ("R1", "LLM"), "R1_vs_B0": ("R1", "B0")}.items():
        rws = sorted(byrow)
        a = sum(hit[x][r] and hit[y][r] for r in rws); bb = sum(hit[x][r] and not hit[y][r] for r in rws)
        c = sum((not hit[x][r]) and hit[y][r] for r in rws); d = sum((not hit[x][r]) and (not hit[y][r]) for r in rws)
        j = J["paired_decision"][pair]
        diff, lo, hi = newcombe10_paired(a, bb, c, d)
        p = mcnemar_exact(bb, c)
        jt = j["table"]
        ok = ((a, bb, c, d) == (jt["both"], jt["only_first"], jt["only_second"], jt["neither"]) and abs(diff - j["diff"]) < 1e-9
              and abs(lo - j["newcombe_paired_ci95"][0]) < 2e-4 and abs(hi - j["newcombe_paired_ci95"][1]) < 2e-4
              and abs(p - j["mcnemar_exact_p"]) <= 1e-9 * max(1, abs(j["mcnemar_exact_p"])) + 1e-15)
        out.append((f"paired {pair}", f"{a}/{bb}/{c}/{d} diff {diff:.4f} [{lo:.4f}, {hi:.4f}] p={p:.3g}", f"{jt['both']}/{jt['only_first']}/{jt['only_second']}/{jt['neither']} diff {j['diff']:.4f} {[round(v,4) for v in j['newcombe_paired_ci95']]} p={j['mcnemar_exact_p']:.3g}", ok))
    # defect-bound numbers from the Critic review: 84 of the 122 R1 hits need a short-name span
    hits_cite = sum(hit["R1_cite_only"].values())
    out.append(("R1 cite-only row hits (Critic: 38/220)", f"{hits_cite}/{T}", "38/220", hits_cite == 38))
    # ---- H10 (Scout, 50) and J11 (Analyst, 20): recomputed from the coded tables and the frozen pair scores
    A = PM / "audit"
    h10 = list(csv.DictReader(open(A / "H10_FULL_NEG_ADJUDICATION.tsv"), delimiter="\t"))
    cb = list(csv.DictReader(open(A / "H10_J11_BLIND_CODER_B.tsv"), delimiter="\t"))
    ids = J["adjudication_need"]["sample_ids_seed_20261210"]
    r1neg = {r["id"] for r in neg if b(r["R1_P"])}
    out.append(("H10 ids == registered draw (50, same order)", len(h10), 50, [r["pair_id"] for r in h10] == ids and len(set(ids)) == 50))
    out.append(("H10 ids are all R1-flagged negatives", sum(r["pair_id"] in r1neg for r in h10), 50, all(r["pair_id"] in r1neg for r in h10)))
    kfp = sum(r["verdict"] == "FALSE_POSITIVE" for r in h10); ktr = sum(r["verdict"] == "TRUE_OVERRULING" for r in h10)
    out.append(("H10 Scout verdicts FP/TRUE", f"{kfp}/{ktr}", "50/0", (kfp, ktr) == (50, 0)))
    lo, hi = wilson(50, 50); out.append(("H10 FP share Wilson (paper 92.9% to 100.0%)", f"[{lo:.3f}, {hi:.3f}]", "[0.929, 1.000]", round(lo, 3) == 0.929 and round(hi, 3) == 1.0))
    lo, hi = wilson(0, 50); out.append(("H10 true share Wilson (paper 0.0% to 7.1%)", f"[{lo:.3f}, {hi:.3f}]", "[0.000, 0.071]", round(hi, 3) == 0.071 and lo < 1e-9))
    lo, hi = wilson(0, 68); out.append(("pooled 0/68 Wilson upper (paper 5.3%)", f"{hi:.4f}", "0.0535", abs(hi - 0.0535) < 5e-4))
    cats = Counter(r["fp_category"] for r in h10)
    out.append(("H10 top categories 23 and 9 of 50", f"{cats['TERM_REFERS_TO_OTHER_CASE']}, {cats['PRIOR_OVERRULING_BY_OTHER_DECISION']}, {len(cats)} categories", "23, 9, 12", (cats['TERM_REFERS_TO_OTHER_CASE'], cats['PRIOR_OVERRULING_BY_OTHER_DECISION'], len(cats)) == (23, 9, 12)))
    out.append(("H10 rows with prior exposure (paper: 33 of 50)", sum(r["exposure"].strip().lower() != "none" for r in h10), 33, sum(r["exposure"].strip().lower() != "none" for r in h10) == 33))
    out.append(("Coder B: 20 rows, all in the 50, all FALSE_POSITIVE", f"{len(cb)}, {sum(r['pair_id'] in set(ids) for r in cb)}, {sum(r['coder_b_code'] == 'FALSE_POSITIVE' for r in cb)}", "20, 20, 20", len(cb) == 20 and all(r["pair_id"] in set(ids) for r in cb) and all(r["coder_b_code"] == "FALSE_POSITIVE" for r in cb)))
    import numpy as _np
    idx = sorted(_np.random.default_rng(20261210).choice(50, 20, replace=False).tolist())
    out.append(("J11 draw rule reproduces Coder B ids and order", idx, "[0,1,3,5,...,49]", [ids[i] for i in idx] == [r["pair_id"] for r in cb]))
    hmap = {r["pair_id"]: r["verdict"] for r in h10}
    agree = sum(hmap[r["pair_id"]] == r["coder_b_code"] for r in cb)
    lo, hi = wilson(agree, 20); out.append(("J11 agreement 20/20 Wilson (paper [0.839, 1.000])", f"{agree}/20 [{lo:.3f}, {hi:.3f}]", "20/20 [0.839, 1.000]", agree == 20 and round(lo, 3) == 0.839 and round(hi, 3) == 1.0))
    lo, hi = wilson(0, 20); out.append(("J11 true share among B's 20 (paper [0.000, 0.161])", f"[{lo:.3f}, {hi:.3f}]", "[0.000, 0.161]", round(hi, 3) == 0.161))
    N = J["fpr_raw"]["R1"]["n"]; rawk = J["fpr_raw"]["R1"]["k"]; pil = J["fpr_corrected"]["R1"]["lower_k"]
    cases = [("bounds before H10 1.74% to 10.05%", pil, rawk, (1.74, 10.05)), ("bounds after H10 6.57% to 10.05%", pil + 50, rawk, (6.57, 10.05)),
             ("coders disagree on item 2: 6.47% to 10.05%", pil + 49, rawk, (6.47, 10.05)), ("item 2 flipped to true: 6.47% to 9.95%", pil + 49, rawk - 1, (6.47, 9.95))]
    for name, lk, uk, (pl, pu) in cases:
        l, u = 100 * lk / N, 100 * uk / N
        out.append((name, f"{lk}/{N} = {l:.2f}%, {uk}/{N} = {u:.2f}%", f"{pl}% to {pu}%", round(l, 2) == pl and round(u, 2) == pu))
    out.append(("coded / uncoded R1 flags after H10 (68 / 36)", f"{pil + 50} / {rawk - pil - 50}", "68 / 36", (pil + 50, rawk - pil - 50) == (68, 36)))
    return out, hit, byrow

def main():
    paper_lines = PAPER.read_text().splitlines()
    sources = load_sources()
    J = json.load(open(PM / "full" / "results_full.json"))
    leaves = list(json_leaves(J))
    kn_nodes = list(json_kn_nodes(J))
    toks, masked, code_lines = tokenise(paper_lines)

    # per-sentence context
    sent_tokens = defaultdict(list)
    for (ln, tok, sent, pos, full) in toks:
        sent_tokens[(ln, sent)].append(tok)

    sys.path.insert(0, str(HERE))
    from rules_paper import RULES  # noqa

    # check raw external pages
    raw_text = {}
    for (_s, _t, fn, _r, _w) in EXTERNAL:
        p = RAW / fn
        raw_text[fn] = p.read_text(errors="replace") if p.exists() else ""

    lock, misses = [], []
    cls_count = Counter()
    for (ln, tok, sent, pos, full) in toks:
        ctx = [c for c in sent_tokens[(ln, sent)] if c != tok]
        t_norm = tok.replace(",", "")
        result = None
        # 1. external page facts
        for (srx, etok, fn, rx, why) in EXTERNAL:
            if tok == etok and re.search(srx, sent) and fn in raw_text and re.search(rx, raw_text[fn]):
                hit_line = next((i + 1 for i, l in enumerate(raw_text[fn].splitlines()) if re.search(rx, l)), 0)
                result = ("EXTERNAL", f"cite_check/raw/{fn}", hit_line, "", f"{why}; pattern /{rx}/ found in the fetched page")
                break
        # 2. manual rules
        if result is None:
            for rule in RULES:
                sent_rx, rtok, src, anchor, note = rule
                if (rtok is None or rtok == tok) and sent_rx.search(sent) and (rtok is not None or True):
                    if src.startswith("@"):  # internal paper structure or derived
                        result = ("RULE", src[1:], 0, "", note); break
                    lines = sources.get(src)
                    if lines is None:
                        continue
                    hitl = next((no for no, raw, nl in lines if anchor.search(nl)), None)
                    if hitl is not None and "[line]" in note and str(hitl) != tok:
                        print("RULE LINE-NUMBER MISMATCH:", src, anchor.pattern, "found at line", hitl, "| token", tok)
                        continue
                    if hitl is None:
                        print("RULE ANCHOR NOT FOUND:", src, anchor.pattern, "| token", tok, "| line", ln)
                        continue
                    result = ("RULE", src, hitl, "", note); break
        # 3. automatic support (text + JSON)
        if result is None:
            sup = find_text_support(tok, sources, ctx)
            jk = find_json_support(tok, leaves, kn_nodes)
            need_ctx = 0 if is_distinctive(tok) else 1
            # choose the best text hit by context overlap, then priority order
            order = {n: i for i, n in enumerate(sources)}
            sup.sort(key=lambda x: (-min(x[2], 3), order[x[0]], x[1]))
            best = next((s for s in sup if s[2] >= need_ctx), None)
            if best is not None and best[0] != "results_full.json":
                result = ("AUTO", best[0], best[1], (";".join(jk[:2]) if is_distinctive(tok) else ""), f"ctx_overlap={best[2]}")
            elif jk and (is_distinctive(tok)):
                result = ("AUTO", "results_full.json", 0, ";".join(jk[:2]), "JSON leaf match")
            elif best is not None:
                result = ("AUTO", best[0], best[1], (";".join(jk[:2]) if is_distinctive(tok) else ""), f"ctx_overlap={best[2]}")
        if result is None:
            misses.append((ln, tok, sent))
            cls_count["MISS"] += 1
            lock.append((ln, tok, "MISS", "", "", "", sent[:140]))
        else:
            cls_count[result[0]] += 1
            lock.append((ln, tok, result[0], result[1], result[2], result[3], result[4]))

    # --- masked-identifier accounting: verify hex prefixes against full digests
    src_sha = {}
    for l in (HERE / "SOURCE_SHA256.txt").read_text().splitlines():
        h, p = l.split("  ", 1); src_sha[h] = p
    # re-hash every file listed (the lock must be current)
    stale = []
    for h, p in src_sha.items():
        if hashlib.sha256(Path(p).read_bytes()).hexdigest() != h:
            stale.append(p)
    hexes = []
    for ln, l in enumerate(paper_lines, 1):
        for m in re.finditer(r"\b(?=[0-9a-f]*[a-f])(?=[0-9a-f]*\d)[0-9a-f]{8,64}\b", l):
            h = m.group(0)
            if h in ("20261210",):
                continue
            match = [p for full, p in src_sha.items() if full.startswith(h)]
            # allow short prefixes of the other digests quoted in sources (e.g. 'e5039dbe', '9c1b760b', pilot ids)
            ok = bool(match)
            alt = None
            if not ok:
                for name, lines in sources.items():
                    for no, raw, nl in lines:
                        if h in nl:
                            alt = f"{name}:{no}"; ok = True; break
                    if alt: break
            hexes.append((ln, h, ok, match[0].replace('/workspace/lab/projects/m3_13/', '') if match else (alt or "")))

    # --- structural checks: Table/Section/Figure/Appendix references
    md = "\n".join(paper_lines)
    n_tables = len(re.findall(r"^: .+", md, re.M))
    heads = [l for l in paper_lines if re.match(r"^#{1,2} ", l)]
    numbered, sec = [], 0
    for l in paper_lines:
        m = re.match(r"^(#{1,2}) (.*)", l)
        if not m:
            continue
        if "{-}" in l or l.startswith("# References"):
            continue
        if m.group(1) == "#":
            sec += 1; sub = 0; numbered.append(f"{sec}")
        else:
            sub += 1; numbered.append(f"{sec}.{sub}")
    ref_problems = []
    for m in re.finditer(r"\b(Table|Section|Figure)\s+(\d+(?:\.\d+)?)", md):
        kind, num = m.group(1), m.group(2)
        if kind == "Table" and int(num) > n_tables:
            ref_problems.append(f"Table {num} (only {n_tables} tables)")
        if kind == "Section" and num not in numbered:
            ref_problems.append(f"Section {num} (sections: {', '.join(numbered)})")
        if kind == "Figure" and num != "1":
            ref_problems.append(f"Figure {num}")

    # --- recompute
    rec, hit, byrow = recompute(J)

    # --- claim checks
    def squash(s):  # whitespace-insensitive
        return re.sub(r"\s+", "", s)
    cr_text = (LAB / "reviews" / "CR_M3_13_STAGE2_20261213.md").read_text()
    m = re.search(r"## 6\. Safe one-line claim\s*\n\"([^\n]*)\"", cr_text)
    cr_claim = m.group(1) if m else ""
    rs_text = (PM / "RESULTS.md").read_text()
    m = re.search(r"verbatim\):\*\* \"([^\n]*?)\"\n", rs_text)
    rs_claim = m.group(1) if m else ""
    ab = re.search(r"abstract: \|\n  ([^\n]*)\n", PAPER.read_text())
    paper_claim = ab.group(1).strip() if ab else ""
    tex = (HERE / "PAPER.tex").read_text() if (HERE / "PAPER.tex").exists() else ""
    def detex(s):
        s = s.replace("\\textless{}", "<").replace("\\textless", "<").replace("\\textgreater{}", ">").replace("\\textgreater", ">").replace("\\%", "%").replace("\\_", "_")
        s = re.sub(r"\\[a-zA-Z]+\{([^}]*)\}", r"\1", s)
        return s
    tex_ok = squash(TASK_CLAIM) in squash(detex(tex)) if tex else None
    pdf_ok = None
    if (HERE / "PAPER.pdf").exists():
        txt = subprocess.run(["pdftotext", "-layout", str(HERE / "PAPER.pdf"), "-"], capture_output=True, text=True).stdout
        flat = re.sub(r"[\s\-\u00ad]+", "", txt)
        pdf_ok = re.sub(r"[\s\-]+", "", TASK_CLAIM) in flat
    claims = [
        ("assignment text == Critic section 6 (CR_M3_13_STAGE2, byte for byte)", TASK_CLAIM == cr_claim),
        ("assignment text == RESULTS.md safe headline (byte for byte)", TASK_CLAIM == rs_claim),
        ("assignment text == PAPER.md abstract first paragraph (byte for byte)", TASK_CLAIM == paper_claim),
        ("claim present in PAPER.tex (whitespace-insensitive)", tex_ok),
        ("claim present in PAPER.pdf text (whitespace and hyphen-insensitive)", pdf_ok),
    ]
    # phrases that would exceed the claim; each hit is listed for review
    body = PAPER.read_text()
    body_wo_claim = body.replace(TASK_CLAIM, "")
    banned = [r"\bbeats?\b", r"\boutperform", r"\bproves?\b", r"\bproven\b", r"rules (are )?(adequate|sufficient)", r"phrase rules (are|were) insufficient", r"usable first pass", r"dominat", r"\bsuperior\b"]
    flags = []
    for rx in banned:
        for mm in re.finditer(rx, body_wo_claim, re.I):
            s = max(0, mm.start() - 70); flags.append((rx, body_wo_claim[s:mm.end() + 70].replace("\n", " ")))

    # --- bib / citations consistency
    bib = (HERE / "references.bib").read_text()
    bib_keys = set(re.findall(r"^@\w+\{([^,]+),", bib, re.M))
    cited = set(re.findall(r"@([A-Za-z0-9_:.-]+)", " ".join(re.findall(r"\[@[^\]]*\]", body))))
    cit_md = (HERE / "CITATIONS.md").read_text()
    in_cit = {k for k in bib_keys if f"| {k} |" in cit_md}
    unverified_part = cit_md.split("## Part B")[1].split("## Part C")[0] if "## Part B" in cit_md else ""
    cite_problems = []
    if cited - bib_keys: cite_problems.append(f"cited but not in bib: {sorted(cited - bib_keys)}")
    if bib_keys - cited: cite_problems.append(f"in bib but never cited: {sorted(bib_keys - cited)}")
    if bib_keys - in_cit: cite_problems.append(f"in bib but not in CITATIONS Part A: {sorted(bib_keys - in_cit)}")
    for name in re.findall(r"Hellyer|Taylor \(2000\)|Dabney", body):
        cite_problems.append(f"unverified name used in PAPER.md: {name}")

    # --- backticked spans that contain digits: each digit group must be a file name that exists, a digest, or appear in a source
    span_rows = []
    for ln, l in enumerate(paper_lines, 1):
        if l.strip().startswith("```"):
            continue
        for m in re.finditer(r"`([^`]*)`", l):
            sp = m.group(1)
            if not re.search(r"\d", sp):
                continue
            ok, why = False, ""
            if sp in {"sha256sum -c"}:
                ok, why = True, "utility name (the digits are part of the command name, not a number)"
            elif re.fullmatch(r"[0-9a-f]{8,64}", sp) and any(h[1] == sp and h[2] for h in hexes):
                ok, why = True, "digest prefix (checked above)"
            elif re.fullmatch(r"[\w./-]+", sp) and (sp in {"PREREG_M3_13.md", "PHRASE_RULES_M3_13.md", "AMENDMENTS.md", "RESULTS.md"} or any(sp in str(pth) for pth in src_sha.values()) or (HERE / sp).exists() or (PM / sp).exists()):
                ok, why = True, "file name that exists"
            else:
                for name, lines in sources.items():
                    hit = next((no for no, raw, nl in lines if sp.replace(" ", "") in nl.replace(" ", "")), None)
                    if hit:
                        ok, why = True, f"{name}:{hit}"; break
            span_rows.append((ln, sp, ok, why))

    # --- write outputs
    with open(HERE / "NUMBER_LOCK.tsv", "w", newline="") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerow(["paper_line", "token", "class", "source", "source_line", "json_key", "note"])
        for r in lock:
            w.writerow(r)
    n_tokens = len(toks)
    rec_fail = [r for r in rec if not r[3]]
    all_ok = (not misses and not rec_fail and not stale and all(c[1] for c in claims) and not ref_problems and not cite_problems and all(h[2] for h in hexes) and all(r[2] for r in span_rows))
    md_out = []
    A = md_out.append
    A("# NUMBER_CHECK for projects/m3_13/paper/PAPER.md (WR-M3-13-V2, 13 Dec 2026)\n")
    A(f"- Result: **{'PASS' if all_ok else 'FAIL'}**; numeric tokens scanned in PAPER.md: {n_tokens}; mapped: {n_tokens - len(misses)}; **misses: {len(misses)}**.")
    A("- Mapping classes: " + ", ".join(f"{k} {v}" for k, v in sorted(cls_count.items())) + ". AUTO = the token string (or its rounded value) was found in a frozen source line or `results_full.json` leaf, with at least one co-occurring token of the same sentence in that line for non-distinctive tokens; RULE = an explicit rule in `rules_paper.py` (sentence pattern + token + anchor line found at run time); EXTERNAL = the number is quoted from a page fetched on 13 Dec 2026 (`cite_check/raw/`), and the pattern was found in that page.")
    A(f"- Masked (not numeric claims): " + ", ".join(f"{k} {v}" for k, v in sorted(masked.items())) + f"; fenced-code lines skipped: {code_lines} (Appendix B prompt and grammar, no numbers beyond placeholders). Masked classes: LIST = ordered-list numbers, REF = Table/Section/Figure/Appendix numbers (checked below), CITE = citation keys, URL, HEXID = digest prefixes (checked below), DECADE = decades such as 1860s, IDENT = identifiers such as R1, AM9, H14, F4, M3-13, b12438, 7B, FILE = backticked file names and commands.")
    A(f"- Lock: `NUMBER_LOCK.tsv` has one row per token with source file, source line and JSON key.")
    A(f"- Source files re-hashed against `SOURCE_SHA256.txt`: {len(src_sha)} files, **{len(stale)} stale**.")
    A(f"- Digest prefixes quoted in the paper: {len(hexes)}; all resolve to a full digest or a source line: {all(h[2] for h in hexes)}.")
    A(f"- Backticked spans containing digits: {len(span_rows)}; unresolved: {[r[:2] for r in span_rows if not r[2]] or 'none'}.")
    A(f"- Table/Section/Figure references: {len(re.findall(r'Table|Section|Figure', md))} mentions scanned (tables in paper: {n_tables}; numbered sections: {', '.join(numbered)}); problems: {ref_problems or 'none'}.")
    A("")
    A("## Independent recomputation from `full/pair_scores_full.tsv` and the H10/J11 coded tables (read-only)\n")
    A("Counts, Wilson intervals, Newcombe-10 paired intervals and exact McNemar p-values were recomputed with the formulas in this script and compared with `results_full.json`. Bootstrap intervals (pair-level, FPR, FPR differences) were not recomputed here; the Critic's review records an independent reproduction to 1e-12.\n")
    A("| item | recomputed | `results_full.json` | match |\n|---|---|---|---|")
    for item, mine, theirs, ok in rec:
        A(f"| {item} | {mine} | {theirs} | {'yes' if ok else '**NO**'} |")
    A("")
    weak = [r for r in lock if r[2] == "AUTO" and "ctx_overlap=0" in r[6]]
    A(f"- AUTO matches with no co-occurring sentence token (distinctive tokens only): {len(weak)}.")
    A("")
    A("## Critic section 6 claim (verbatim check)\n")
    A("| check | result |\n|---|---|")
    for name, ok in claims:
        A(f"| {name} | {'yes' if ok else ('n/a' if ok is None else '**NO**')} |")
    A("")
    A("## Wording scan (phrases that could exceed the claim)\n")
    if flags:
        A("Each hit was read in context; hits that are negations or descriptions of what the paper does *not* claim are acceptable.\n")
        for rx, ctx in flags:
            A(f"- `{rx}`: ...{ctx}...")
    else:
        A("No banned phrase occurs outside the claim sentence itself.")
    A("")
    A("## Citation consistency\n")
    A(f"- Keys cited in PAPER.md: {len(cited)}; entries in `references.bib`: {len(bib_keys)}; entries in CITATIONS.md Part A: {len(in_cit)}; problems: {cite_problems or 'none'}.")
    A("")
    A("## Flags (discrepancies in the source files, reported, not resolved)\n")
    A("See Appendix A of PAPER.md. Summary: (1) `results_full.json` still carries status \"PROVISIONAL - PENDING CRITIC STAGE-2 REVIEW\"; (2) the Critic's review cites RESULTS.md at e5039dbe, on-disk is f609c4d0 (post-F1..F7); (3) McNemar p for R1 vs the 7B prompt is printed 1.27e-5 (review) and 1.3e-05 (RESULTS.md); (4) the review calls the CITE118/NAME103 CI \"+-0.13\" where RESULTS.md says it runs to +0.150; (5) PREREG words H with the gloss \"rules insufficient\", which AM4 narrowed.")
    A("")
    A("## Misses\n")
    if misses:
        for ln, tok, sent in misses:
            A(f"- line {ln}: `{tok}` in: {sent[:200]}")
    else:
        A("None.")
    (HERE / "NUMBER_CHECK.md").write_text("\n".join(md_out) + "\n")
    print(f"tokens {n_tokens}, misses {len(misses)}, recompute fails {len(rec_fail)}, stale {len(stale)}, claim checks {[c[1] for c in claims]}, ref problems {ref_problems}, cite problems {cite_problems}, hex ok {all(h[2] for h in hexes)}")
    for ln, tok, sent in misses[:80]:
        print(f"MISS L{ln} {tok!r}: {sent[:160]}")
    for r in rec_fail:
        print("RECOMPUTE FAIL", r)
    return 0 if all_ok else 1

if __name__ == "__main__":
    sys.exit(main())
