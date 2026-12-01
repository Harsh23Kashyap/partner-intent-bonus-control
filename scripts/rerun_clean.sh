#!/bin/bash
# Clean rerun (stage 11). Two steps, each with receipts under results/rerun/:
#   rerun_clean.sh env <name>            fresh venv from environment/uv.lock with the uv cache off (light, no lock)
#   rerun_clean.sh run <name> <workers>  tests, every arm, analysis and the comparison with run-1, through the lock:
#     cd toolkit && python3 -m prt heavy -- /bin/bash <package>/scripts/rerun_clean.sh run rerun-1 10
# The sealed scripts run unchanged; only the interpreter, the output directory and the worker count differ from run-1.
set -u
STEP="${1:?usage: rerun_clean.sh env|run <name> [workers]}"
NAME="${2:?usage: rerun_clean.sh env|run <name> [workers]}"
WORKERS="${3:-12}"
PKG="$(cd "$(dirname "$0")/.." && pwd)"
cd "$PKG" || exit 1
R=results/rerun
FRESH="$PKG/environment/.venv-$NAME"
SCRATCH="$PKG/environment/.scratch-$NAME"
HOST_PY=/opt/homebrew/bin/python3
CLEAN=(/usr/bin/env -i PATH=/usr/bin:/bin HOME=/var/empty LANG=C PYTHONHASHSEED=0 PYTHONDONTWRITEBYTECODE=1
       PYTHONPYCACHEPREFIX="$SCRATCH/pycache" MPLCONFIGDIR="$SCRATCH/mpl" TMPDIR="$SCRATCH/tmp")

if [ "$STEP" = env ]; then
  if [ -e "$FRESH" ] || [ -e "$SCRATCH" ]; then echo "refusing: $FRESH or $SCRATCH exists"; exit 1; fi
  mkdir -p "$SCRATCH/pycache" "$SCRATCH/mpl" "$SCRATCH/tmp" "$R"
  "${CLEAN[@]}" UV_PROJECT_ENVIRONMENT="$FRESH" UV_NO_CACHE=1 UV_PYTHON_DOWNLOADS=never \
    "$HOST_PY" scripts/receipt.py --out "$R/receipt-env-$NAME.json.gz" --timeout 600 -- \
    /opt/homebrew/bin/uv --directory environment sync --frozen --no-build --no-cache \
    --python /opt/homebrew/opt/python@3.11/bin/python3.11 || exit 1
  "$FRESH/bin/python" -c "import sys, numpy, gymnasium, matplotlib; print(sys.version.split()[0], numpy.__version__, gymnasium.__version__, matplotlib.__version__)"
  exit $?
fi

[ "$STEP" = run ] || { echo "unknown step $STEP"; exit 2; }
PY="$FRESH/bin/python"
[ -x "$PY" ] || { echo "no fresh venv at $FRESH; run the env step first"; exit 1; }
echo "rerun: lock taken at $(date +%Y-%m-%dT%H:%M:%S%z), $WORKERS workers"
"${CLEAN[@]}" "$HOST_PY" scripts/receipt.py --out "$R/receipt-tests-$NAME.json.gz" --timeout 900 -- \
  "$PY" -m pytest -q -p no:cacheprovider -W ignore::DeprecationWarning tests || exit 1
"${CLEAN[@]}" "$HOST_PY" scripts/receipt.py --out "$R/receipt-$NAME.json.gz" --timeout 3600 -- \
  "$PY" scripts/run_eval.py --out "$R/$NAME" --workers "$WORKERS" || exit 1
"${CLEAN[@]}" "$HOST_PY" scripts/receipt.py --out "$R/receipt-analysis-$NAME.json.gz" --timeout 900 -- \
  "$PY" scripts/analyze_eval.py "$R/$NAME" "$R/analysis-$NAME.json" || exit 1
"${CLEAN[@]}" "$HOST_PY" validate/compare_rerun.py results/extension/run-1 results/extension/analysis-run-1.json \
  "$R/$NAME" "$R/analysis-$NAME.json" results/rerun.json
echo "rerun: exit=$? at $(date +%Y-%m-%dT%H:%M:%S%z)"
