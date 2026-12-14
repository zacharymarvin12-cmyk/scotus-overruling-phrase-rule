#!/bin/bash
# Fresh-clone reproduction on a stock Debian/Ubuntu Python 3.13 (PEP 668: no system-wide pip, so a venv is used).
#   ./scripts/quickstart.sh
# Steps: verify every shipped file against SHA256SUMS, create .venv, install the pinned packages from
# repro-bundle/requirements.txt, then run the bundle's offline reproduce.sh into .repro-work/out (must not exist).
set -euo pipefail
cd "$(dirname "$0")/.."
sha256sum --quiet -c SHA256SUMS
[ -x .venv/bin/python ] || python3 -m venv .venv
.venv/bin/python -m pip install --quiet --disable-pip-version-check --retries 5 --timeout 60 -r repro-bundle/requirements.txt
rm -rf .repro-work && mkdir -p .repro-work
PYTHON="$PWD/.venv/bin/python" PYTHONDONTWRITEBYTECODE=1 bash repro-bundle/reproduce.sh "$PWD/.repro-work/out"
echo "quickstart exit=0"
