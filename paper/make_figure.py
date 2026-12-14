#!/usr/bin/env python3
"""Draw Figure 1 (decision-level recall and raw FPR with 95% intervals) from the frozen results_full.json.

Reads only /workspace/lab/projects/m3_13/full/results_full.json (read-only). Writes fig1_recall_fpr.png.
Deterministic: fixed fonts, no timestamp metadata. No number is recomputed here.
"""
import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

SRC = Path("/workspace/lab/projects/m3_13/full/results_full.json")
d = json.loads(SRC.read_text())
dl, fr = d["decision_level"], d["fpr_raw"]

rec = [("R1 (primary)", "R1"), ("R2 (same sentence)", "R2"), ("Lab R3", "R3"),
       ("R1 cite-only", "R1_cite_only"), ("7B LLM prompt", "LLM")]
fpr = [("R1 (primary)", "R1"), ("R2 (same sentence)", "R2"), ("Lab R3", "Lab_R3"),
       ("R1 cite-only", "R1_cite_only"), ("7B LLM prompt", "LLM")]

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "svg.fonttype": "none"})
fig, (a1, a2) = plt.subplots(1, 2, figsize=(9.2, 3.3), gridspec_kw={"width_ratios": [1.15, 1]})

for i, (lab, key) in enumerate(rec):
    r = dl[key]
    p, (lo, hi) = r["p"], r["wilson95"]
    a1.errorbar(p, i, xerr=[[p - lo], [hi - p]], fmt="o", color="#1f4e79", capsize=3)
    a1.text(1.0, i, f'{r["k"]}/{r["n"]}', va="center", ha="left", fontsize=8)
a1.axvline(0.75, color="#b22222", ls="--", lw=1)
a1.axvline(0.85, color="#555555", ls=":", lw=1)
a1.set_yticks(range(len(rec))); a1.set_yticklabels([l for l, _ in rec]); a1.invert_yaxis()
a1.set_xlim(0, 1.0); a1.set_ylim(len(rec) - 0.5, -0.75); a1.set_xlabel("Decision-level recall (220 rows with text), Wilson 95% interval")
a1.set_title("Recall", fontsize=10, loc="left")
a1.text(0.755, -0.62, "0.75", color="#b22222", fontsize=8)
a1.text(0.855, -0.62, "0.85", color="#555555", fontsize=8)

for i, (lab, key) in enumerate(fpr):
    r = fr[key]
    p, lo, hi = r["estimate"], r["lo"], r["hi"]
    a2.errorbar(p, i, xerr=[[p - lo], [hi - p]], fmt="s", color="#7f3f00", capsize=3)
    a2.text(0.205, i, f'{r["k"]}/{r["n"]}', va="center", ha="left", fontsize=8)
a2.axvline(0.10, color="#555555", ls=":", lw=1)
a2.set_yticks(range(len(fpr))); a2.set_yticklabels([]); a2.invert_yaxis()
a2.set_xlim(0, 0.28); a2.set_ylim(len(fpr) - 0.5, -0.75); a2.set_xlabel("Raw FPR on 1,035 same-opinion co-cited negatives,\ndecision-cluster bootstrap 95% interval")
a2.set_title("False-positive rate (unadjudicated)", fontsize=10, loc="left")
for a in (a1, a2):
    a.grid(axis="x", alpha=0.25)
fig.tight_layout()
fig.savefig("fig1_recall_fpr.png", dpi=200, metadata={"Software": None})
print("wrote fig1_recall_fpr.png")
