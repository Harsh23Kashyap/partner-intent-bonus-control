"""Check that episodes repeated across two runs (same arm, maze, pair, trial and seed) gave identical outcomes.

python scripts/compare_runs.py results/baseline/run-1 results/baseline/run-2 results/baseline/determinism-run-1-run-2.json
"""
import json
import sys

FIELDS = ("steps", "success", "switches", "tie_active", "tie_changed")


def load(run_dir):
    with open(f"{run_dir}/episodes.jsonl") as f:
        rows = [json.loads(line) for line in f if line.strip()]
    return {(r["arm"], r["maze"], tuple(r["start"]), tuple(r["goal"]), r["trial"], r["seed"]): r for r in rows}


def main(a_dir, b_dir, out_path):
    a, b = load(a_dir), load(b_dir)
    shared = sorted(set(a) & set(b))
    diffs = [{"key": list(k[:2]) + [list(k[2]), list(k[3])] + list(k[4:]),
              "a": {f: a[k][f] for f in FIELDS}, "b": {f: b[k][f] for f in FIELDS}}
             for k in shared if any(a[k][f] != b[k][f] for f in FIELDS)]
    out = {"runs": [a_dir, b_dir], "compared_fields": FIELDS, "shared_episodes": len(shared),
           "identical": len(shared) - len(diffs), "differences": diffs}
    with open(out_path, "x") as f:
        json.dump(out, f, indent=1)
    print(json.dumps({k: v for k, v in out.items() if k != "differences"}, indent=1), len(diffs), "differences")


if __name__ == "__main__":
    main(*sys.argv[1:4])
