#!/bin/bash
# Tests, timing preflight, then baseline run 1, each with a receipt. Start it with: prt heavy -- /bin/bash run_baseline.sh
set -u
PKG="$(cd "$(dirname "$0")/.." && pwd)"
cd "$PKG" || exit 1
CLEAN=(/usr/bin/env -i PATH=/usr/bin:/bin HOME=/var/empty LANG=C PYTHONHASHSEED=0 PYTHONDONTWRITEBYTECODE=1
       MPLCONFIGDIR="$PKG/environment/.mplconfig")
HOST_PY=/opt/homebrew/bin/python3
PY="$PKG/environment/.venv/bin/python"
R=results/baseline

"${CLEAN[@]}" "$HOST_PY" scripts/receipt.py --out "$R/receipt-tests.json.gz" --timeout 600 -- \
  "$PY" -m pytest -q -p no:cacheprovider -W ignore::DeprecationWarning tests || exit 1
"${CLEAN[@]}" "$HOST_PY" scripts/receipt.py --out "$R/receipt-preflight.json.gz" --timeout 900 -- \
  "$PY" scripts/run_dev.py --out "$R/preflight" --arms none,discounted,single_step,self_plan,heuristic \
  --strata 5-8,9-12 --per-stratum 1 --workers 10 || exit 1
"${CLEAN[@]}" "$HOST_PY" scripts/receipt.py --out "$R/receipt-run-1.json.gz" --timeout 1200 -- \
  "$PY" scripts/run_dev.py --out "$R/run-1" --arms none,discounted,single_step,heuristic \
  --strata 1-4,5-8,9-12,13-21 --per-stratum 8 --workers 12
