"""Primary and secondary analysis of one evaluation run, as fixed in PROTOCOL.md.

python scripts/analyze_eval.py results/extension/run-1 results/extension/analysis-run-1.json

Refuses to start if the seal does not match or the output file exists.
"""
import json
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
from coordexp import analysis, guard  # noqa: E402
from prt import integrity  # noqa: E402  (on sys.path through guard)


def load_jsonl(path):
    with open(path) as f:
        return [json.loads(line) for line in f if line.strip()]


def main(run_rel, out_rel, seal_rel="results/freeze.json"):
    problems = guard.preflight(PKG, [out_rel], seal_rel)
    if problems:
        sys.exit("refusing to start: " + "; ".join(problems))
    run = os.path.join(PKG, run_rel)
    with open(os.path.join(run, "plan.json")) as f:
        plan = json.load(f)
    episodes = load_jsonl(os.path.join(run, "episodes.jsonl"))
    failures = load_jsonl(os.path.join(run, "failures.jsonl"))
    result = analysis.analyze(plan["order"], episodes, failures)
    result["inputs"] = {os.path.join(run_rel, n): integrity.sha256_file(os.path.join(run, n))
                        for n in ("plan.json", "episodes.jsonl", "failures.jsonl", "run.json") if os.path.exists(os.path.join(run, n))}
    with integrity.open_new(os.path.join(PKG, out_rel)) as f:
        json.dump(result, f, indent=1)
    print(json.dumps({k: result.get(k) for k in ("pairs_analysed", "primary_class", "reading", "primary")}, indent=1))


if __name__ == "__main__":
    main(*sys.argv[1:])
