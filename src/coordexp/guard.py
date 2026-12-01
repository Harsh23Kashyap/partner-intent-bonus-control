"""Start checks shared by the evaluation scripts: the seal must match and no output may exist yet."""
import os
import sys

PKG_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TOOLKIT = os.path.join(os.path.dirname(os.path.dirname(PKG_ROOT)), "toolkit")
if TOOLKIT not in sys.path:
    sys.path.insert(0, TOOLKIT)
from prt import integrity  # noqa: E402


def preflight(pkg, outputs, seal_rel="results/freeze.json"):
    """Problems that stop a run: a missing or mismatched seal, or an output path that already exists."""
    if not os.path.exists(os.path.join(pkg, seal_rel)):
        return [f"no seal at {seal_rel}"]
    problems = integrity.check_seal(pkg, seal_rel)
    problems += [f"{rel} exists; results are never overwritten" for rel in outputs if os.path.exists(os.path.join(pkg, rel))]
    return problems
