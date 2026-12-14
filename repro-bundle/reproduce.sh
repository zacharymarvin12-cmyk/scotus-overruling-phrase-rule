#!/usr/bin/env bash
# M3-13 private reproducibility bundle: rule-arm scoring + decision numbers from hashed inputs.
# Run from anywhere; operates only on files inside this bundle directory. No network. Needs python3 + numpy (see requirements.txt).
#   usage: ./reproduce.sh [OUT_DIR]      (default OUT_DIR=<bundle>/repro_out ; must not exist or must be empty)
#   env:   PYTHON=/usr/bin/python3 (default python3)
set -euo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
export PYTHONDONTWRITEBYTECODE=1
PY="${PYTHON:-python3}"
OUT="${1:-$HERE/repro_out}"
T0=$(date +%s)
fail() { echo "REPRODUCE FAIL: $*" >&2; exit 1; }
cd "$HERE"

echo "== [0] environment"
"$PY" -c 'import sys, numpy; print("python", sys.version.split()[0], sys.executable, "| numpy", numpy.__version__)'
"$PY" -c 'import numpy,sys; sys.exit(0 if numpy.__version__=="2.5.5" else 3)' || echo "WARNING: numpy != 2.5.5 (pinned in requirements.txt); byte-identity is only guaranteed on the pinned version"

echo "== [1] verify hashed inputs (INPUTS.sha256)"
sha256sum -c --quiet INPUTS.sha256 || fail "input hash mismatch"
echo "inputs OK: $(wc -l < INPUTS.sha256) files"
LLM_SHA=$(sha256sum m3_13/full/llm_full_results.jsonl | cut -d' ' -f1)
[ "$LLM_SHA" = "e645e64e9019d3b54e31c0b80825bf5bbe1cbb221819c9d17a1f878ab953b85f" ] || fail "llm_full_results.jsonl sha mismatch ($LLM_SHA)"
echo "LLM-arm results file sha256 verified: $LLM_SHA"

echo "== [2] fresh output directory: $OUT"
if [ -e "$OUT" ] && [ -n "$(ls -A "$OUT" 2>/dev/null)" ]; then fail "OUT_DIR not empty: $OUT"; fi
mkdir -p "$OUT"
OUT="$(cd "$OUT" && pwd)"

echo "== [3] rule-arm scoring (frozen score_full.py 66137ae6, path-rebased copy; see README)"
"$PY" rebase_score_full.py m3_13/full/score_full.py "$OUT"
M313_BUNDLE_ROOT="$HERE" M313_OUT_DIR="$OUT" "$PY" "$OUT/score_full.rebased.py" | tee "$OUT/score_full.log"

echo "== [4] byte-identity of pair_scores_full.tsv against frozen reference"
REF_TSV=m3_13/full/pair_scores_full.tsv
cmp "$REF_TSV" "$OUT/pair_scores_full.tsv" || fail "pair_scores_full.tsv differs from frozen reference"
REF_SHA=$(sha256sum "$REF_TSV" | cut -d' ' -f1); NEW_SHA=$(sha256sum "$OUT/pair_scores_full.tsv" | cut -d' ' -f1)
[ "$REF_SHA" = "$NEW_SHA" ] || fail "pair_scores sha mismatch"
[ "$REF_SHA" = "f146d69009902845de2abeeeb6f5b82577da2956106a34c7e46372b918499e78" ] || fail "reference pair_scores sha unexpected"
echo "pair_scores_full.tsv BYTE-IDENTICAL: sha256=$NEW_SHA"

echo "== [5] decision numbers: regenerated results_full.json (decide_full.py 2158e4ef called inside scoring run) vs frozen reference e0327385"
"$PY" compare_results.py m3_13/full/results_full.json "$OUT/results_full.json" || fail "results_full.json does not reconcile (0 errors required)"

echo "== [6] frozen inputs unchanged after run; no bytecode"
sha256sum -c --quiet INPUTS.sha256 || fail "inputs changed during run"
PYC=$(find "$HERE" -name __pycache__ -o -name '*.pyc' | wc -l)
[ "$PYC" = "0" ] || fail "found $PYC __pycache__/pyc entries"
echo "REPRODUCE OK: pair_scores byte-identical, results_full.json 0 mismatches, 0 __pycache__, $(( $(date +%s) - T0 )) s"
