"""Run one expensive command and keep a gzip receipt through the toolkit's run_with_receipt.

python3 scripts/receipt.py --out results/baseline/receipt-1.json.gz --timeout 3600 -- <command ...>
"""
import argparse
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOOLKIT = os.path.join(os.path.dirname(os.path.dirname(PKG)), "toolkit")
sys.path.insert(0, TOOLKIT)
from prt import integrity  # noqa: E402

INPUTS = ["environment/uv.lock", "environment/pyproject.toml", "environment/upstream-inputs.json",
          "src/coordexp/episode.py", "src/coordexp/cohort.py", "src/coordexp/upstream.py", "scripts/run_dev.py",
          "src/coordexp/evaluation.py", "src/coordexp/analysis.py", "src/coordexp/guard.py", "scripts/run_eval.py",
          "scripts/analyze_eval.py", "results/eval-cohort.json", "PROTOCOL.md", "results/freeze.json"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--timeout", type=int, default=3600)
    ap.add_argument("cmd", nargs=argparse.REMAINDER)
    a = ap.parse_args()
    cmd = a.cmd[1:] if a.cmd[:1] == ["--"] else a.cmd
    rec = integrity.run_with_receipt(cmd, os.path.join(PKG, a.out), cwd=PKG, timeout=a.timeout,
                                     inputs=[os.path.join(PKG, p) for p in INPUTS if os.path.exists(os.path.join(PKG, p))])
    sys.stdout.write(rec["stdout"][-2000:])
    sys.stderr.write(rec["stderr"][-2000:])
    print(f"receipt: returncode={rec['returncode']} timed_out={rec['timed_out']} seconds={rec['seconds']}")
    return 0 if rec["returncode"] == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
