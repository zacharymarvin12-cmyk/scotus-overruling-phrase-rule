#!/bin/bash
# Build PAPER.pdf from PAPER.md. Free tools only (pandoc 3.14, tectonic 0.17).
# Invoke under nice -n 19; run pandoc and tectonic sequentially, never in parallel.
set -euo pipefail
cd "$(dirname "$0")"
# SOURCE_DATE_EPOCH is fixed on purpose: 1797174000 = 2026-12-13 15:00:00 UTC, the pinned
# CreationDate of this PDF (see tools/offline/REPRO_BUILDS_20261126.md). Tectonic 0.17 takes the
# PDF CreationDate/ModDate and the trailer /ID from SOURCE_DATE_EPOCH, so two builds of the same
# sources are byte-identical. FORCE_SOURCE_DATE=1 is the TeX Live switch for fallback engines.
export SOURCE_DATE_EPOCH=1797174000
export FORCE_SOURCE_DATE=1
KIT=/workspace/lab/tools/offline
if [ -z "${TECTONIC_CACHE_DIR:-}" ] && [ -d "$KIT/tectonic_cache" ]; then
  export TECTONIC_CACHE_DIR="$KIT/tectonic_cache"
fi
PANDOC="${PANDOC:-$KIT/pandoc/pandoc-3.14/bin/pandoc}"
[ -x "$PANDOC" ] || PANDOC=/workspace/lab/tools/offline/pandoc/pandoc-3.14/bin/pandoc
TECTONIC="${TECTONIC:-/home/box/.local/bin/tectonic}"
[ -x "$TECTONIC" ] || TECTONIC="$KIT/tectonic-0.17.0/tectonic"
[ -x "$TECTONIC" ] || TECTONIC="$(command -v tectonic)"

# Figure 1 is drawn from the frozen results_full.json (read-only) and is byte-stable.
python3 make_figure.py

"$PANDOC" PAPER.md \
  --standalone \
  --from markdown \
  --to latex \
  --output PAPER.tex \
  --number-sections \
  --bibliography=references.bib \
  --citeproc \
  --csl=ieee.csl \
  --variable=geometry:margin=1in \
  --variable=fontsize=11pt \
  --variable=documentclass=article \
  --include-in-header=header-includes.tex \
  --metadata=link-citations:true

python3 postprocess.py
"$TECTONIC" -X compile --keep-logs --keep-intermediates PAPER.tex
echo "Wrote PAPER.pdf"
