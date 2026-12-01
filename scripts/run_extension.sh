#!/bin/bash
# Tests, evaluation run, analysis, each with a receipt. From toolkit/: python3 -m prt heavy -- /bin/bash <package>/scripts/run_extension.sh run-1
set -u
RUN="${1:?usage: run_extension.sh <run name>}"
PKG="$(cd "$(dirname "$0")/.." && pwd)"
cd "$PKG" || exit 1
CLEAN=(/usr/bin/env -i PATH=/usr/bin:/bin HOME=/var/empty LANG=C PYTHONHASHSEED=0 PYTHONDONTWRITEBYTECODE=1
       MPLCONFIGDIR="$PKG/environment/.mplconfig")
HOST_PY=/opt/homebrew/bin/python3
PY="$PKG/environment/.venv/bin/python"
R=results/extension

"${CLEAN[@]}" "$HOST_PY" scripts/receipt.py --out "$R/receipt-tests-$RUN.json.gz" --timeout 900 -- \
  "$PY" -m pytest -q -p no:cacheprovider -W ignore::DeprecationWarning tests || exit 1
"${CLEAN[@]}" "$HOST_PY" scripts/receipt.py --out "$R/receipt-$RUN.json.gz" --timeout 3600 -- \
  "$PY" scripts/run_eval.py --out "$R/$RUN" --workers 12 || exit 1
"${CLEAN[@]}" "$HOST_PY" scripts/receipt.py --out "$R/receipt-analysis-$RUN.json.gz" --timeout 900 -- \
  "$PY" scripts/analyze_eval.py "$R/$RUN" "$R/analysis-$RUN.json"
