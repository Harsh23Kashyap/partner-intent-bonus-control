#!/bin/bash
# T1 follow-up (BASELINE_FIDELITY.md): arms A and B on 288 pairs; run 1's 72 pairs repeat with their seeds.
set -u
PKG="$(cd "$(dirname "$0")/.." && pwd)"
cd "$PKG" || exit 1
CLEAN=(/usr/bin/env -i PATH=/usr/bin:/bin HOME=/var/empty LANG=C PYTHONHASHSEED=0 PYTHONDONTWRITEBYTECODE=1
       MPLCONFIGDIR="$PKG/environment/.mplconfig")
"${CLEAN[@]}" /opt/homebrew/bin/python3 scripts/receipt.py --out results/baseline/receipt-run-2.json.gz --timeout 1200 -- \
  "$PKG/environment/.venv/bin/python" scripts/run_dev.py --out results/baseline/run-2 --arms none,discounted \
  --strata 5-8,9-12,13-21 --per-stratum 32 --workers 12
