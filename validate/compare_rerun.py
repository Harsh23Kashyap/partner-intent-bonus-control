"""Compare the clean rerun with the first run under PROTOCOL.md's rerun tolerance, and write results/rerun.json.

python3 validate/compare_rerun.py results/extension/run-1 results/extension/analysis-run-1.json \
    results/rerun/rerun-1 results/rerun/analysis-rerun-1.json results/rerun.json

Standard library only; imports nothing from coordexp. Episodes are compared per (pair index, arm) as a set,
because episodes.jsonl is in finish order. Timing fields and the input hashes that depend on them are excluded.
"""
import glob
import gzip
import hashlib
import json
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EPISODE_FIELDS = ("steps", "success", "switches", "tie_active", "tie_changed", "seed", "maze", "start", "goal")
RUN_FIELDS = ("episodes", "failures", "jobs_planned", "stopped_by", "upstream_commit")
TIMING_FIELDS = {"seconds", "wall_seconds", "episode_seconds", "seconds_total", "seconds_per_step"}


def load(rel):
    with open(os.path.join(PKG, rel)) as f:
        return json.load(f)


def jsonl(rel):
    with open(os.path.join(PKG, rel)) as f:
        return [json.loads(line) for line in f if line.strip()]


def sha(rel):
    with open(os.path.join(PKG, rel), "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def walk(a, b, path, compared, diffs):
    if isinstance(a, dict) and isinstance(b, dict):
        for k in sorted(set(a) | set(b)):
            if k in TIMING_FIELDS or (path == "" and k == "inputs"):
                continue
            if k not in a or k not in b:
                diffs.append(f"analysis{path}/{k}: present in only one run")
            else:
                walk(a[k], b[k], f"{path}/{k}", compared, diffs)
    else:
        compared.append(f"analysis{path}")
        if a != b:
            diffs.append(f"analysis{path}: {json.dumps(a)} vs {json.dumps(b)}")


def main(run1, ana1, run2, ana2, out_rel):
    out = os.path.join(PKG, out_rel)
    if os.path.exists(out):
        sys.exit(f"refusing: {out_rel} exists")
    diffs, compared, info = [], [], {}

    e1 = {(e["index"], e["arm"]): e for e in jsonl(f"{run1}/episodes.jsonl")}
    e2 = {(e["index"], e["arm"]): e for e in jsonl(f"{run2}/episodes.jsonl")}
    only1, only2 = sorted(set(e1) - set(e2)), sorted(set(e2) - set(e1))
    if only1 or only2:
        diffs.append(f"episodes: {len(only1)} only in the first run, {len(only2)} only in the rerun")
    changed = [k for k in sorted(set(e1) & set(e2)) if any(e1[k].get(f) != e2[k].get(f) for f in EPISODE_FIELDS)]
    diffs += [f"episode {k}: " + ", ".join(f"{f} {e1[k].get(f)} vs {e2[k].get(f)}" for f in EPISODE_FIELDS
                                            if e1[k].get(f) != e2[k].get(f)) for k in changed[:20]]
    if len(changed) > 20:
        diffs.append(f"{len(changed) - 20} more episodes differ")
    compared.append(f"episodes.jsonl per (index, arm): {', '.join(EPISODE_FIELDS)} ({len(set(e1) & set(e2))} keys in both)")
    info["episodes"] = {"first_run": len(e1), "rerun": len(e2), "differing": len(changed),
                        "attempts_differing": sum(e1[k].get("attempt") != e2[k].get("attempt") for k in set(e1) & set(e2)),
                        "same_line_order": [(e["index"], e["arm"]) for e in jsonl(f"{run1}/episodes.jsonl")] ==
                        [(e["index"], e["arm"]) for e in jsonl(f"{run2}/episodes.jsonl")]}

    p1, p2 = load(f"{run1}/plan.json"), load(f"{run2}/plan.json")
    compared.append("plan.json, every field")
    if p1 != p2:
        diffs += [f"plan.json/{k}: differs" for k in sorted(set(p1) | set(p2)) if p1.get(k) != p2.get(k)]
    info["plan_json_bytes_identical"] = sha(f"{run1}/plan.json") == sha(f"{run2}/plan.json")

    f1 = sorted((f["index"], f["arm"], f["seed"]) for f in jsonl(f"{run1}/failures.jsonl"))
    f2 = sorted((f["index"], f["arm"], f["seed"]) for f in jsonl(f"{run2}/failures.jsonl"))
    compared.append("failures.jsonl as a set of (index, arm, seed)")
    if f1 != f2:
        diffs.append(f"failures: {f1} vs {f2}")

    r1, r2 = load(f"{run1}/run.json"), load(f"{run2}/run.json")
    for k in RUN_FIELDS:
        compared.append(f"run.json/{k}")
        if r1.get(k) != r2.get(k):
            diffs.append(f"run.json/{k}: {r1.get(k)} vs {r2.get(k)}")
    info["timing"] = {"first_run": {k: r1.get(k) for k in ("workers", "wall_seconds", "episode_seconds")},
                      "rerun": {k: r2.get(k) for k in ("workers", "wall_seconds", "episode_seconds")}}

    a1, a2 = load(ana1), load(ana2)
    walk(a1, a2, "", compared, diffs)
    for name in ("plan.json", "failures.jsonl"):
        h1, h2 = a1["inputs"].get(f"{run1}/{name}"), a2["inputs"].get(f"{run2}/{name}")
        compared.append(f"analysis/inputs/{name} sha256")
        if h1 != h2 or h1 is None:
            diffs.append(f"analysis/inputs/{name}: {h1} vs {h2}")

    rerun_dir = os.path.dirname(run2)
    name = os.path.basename(run2)
    commands, receipts = [], {}
    for path in sorted(glob.glob(os.path.join(PKG, rerun_dir, f"receipt-*{name}.json.gz"))):
        with gzip.open(path) as f:
            rec = json.load(f)
        rel = os.path.relpath(path, PKG)
        commands.append(" ".join(rec["cmd"]))
        receipts[rel] = {"returncode": rec["returncode"], "timed_out": rec["timed_out"], "seconds": rec["seconds"], "sha256": sha(rel)}
        if rec["returncode"] != 0 or rec["timed_out"]:
            diffs.append(f"{rel}: returncode {rec['returncode']}, timed_out {rec['timed_out']}")

    record = {
        "label": "clean rerun",
        "environment": ("fresh venv environment/.venv-" + name + " built by uv sync --frozen --no-build --no-cache from "
                        "environment/uv.lock (18 wheels downloaded, uv cache off); every step under env -i with HOME=/var/empty, "
                        "PYTHONHASHSEED=0, PYTHONDONTWRITEBYTECODE=1, and PYTHONPYCACHEPREFIX, MPLCONFIGDIR and TMPDIR pointing at "
                        "new empty directories; pytest cache provider off; sealed scripts unchanged; upstream checkout re-hashed "
                        "against environment/upstream-inputs.json by the runner"),
        "commands": [f"cd {PKG} && /bin/bash scripts/rerun_clean.sh env {name}",
                     f"cd {os.path.join(os.path.dirname(os.path.dirname(PKG)), 'toolkit')} && python3 -m prt heavy -- "
                     f"/bin/bash {PKG}/scripts/rerun_clean.sh run {name} {r2.get('workers')}"] + commands,
        "compared": compared,
        "excluded_fields": sorted(TIMING_FIELDS) + ["run.json/command", "run.json/workers",
                                                     "analysis/inputs episodes.jsonl and run.json sha256 (finish order and timing)"],
        "tolerances": {"every compared field": "exact"},
        "matched": not diffs,
        "differences": diffs,
        "first_run": {"dir": run1, "analysis": ana1, "analysis_sha256": sha(ana1)},
        "rerun": {"dir": run2, "analysis": ana2, "analysis_sha256": sha(ana2),
                  "episodes_sha256": sha(f"{run2}/episodes.jsonl"), "receipts": receipts},
        "info": info,
    }
    with open(out, "x") as f:
        json.dump(record, f, indent=1)
        f.write("\n")
    print(f"rerun matched={record['matched']}: {len(compared)} field groups compared, {len(diffs)} differences")
    return 0 if record["matched"] else 1


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:]))
