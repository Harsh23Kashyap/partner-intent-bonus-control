"""Summarise a development run and score it against the tolerances in BASELINE_FIDELITY.md.

python scripts/summarize.py results/baseline/run-1 results/baseline/summary-run-1.json
"""
import json
import math
import sys

import numpy as np

STRATA = [(1, 4), (5, 8), (9, 12), (13, 21)]
MCTS = ("none", "discounted", "single_step")
BOOT = 10000


def load(run_dir):
    with open(f"{run_dir}/episodes.jsonl") as f:
        return [json.loads(line) for line in f if line.strip()]


def key(r):
    return (r["maze"], tuple(r["start"]), tuple(r["goal"]), r["trial"])


def gmean(xs):
    return float(math.exp(np.mean(np.log(xs)))) if len(xs) else None


def describe(rows):
    steps = [r["steps"] for r in rows]
    return {"n": len(rows), "successes": sum(r["success"] for r in rows),
            "success_rate": round(sum(r["success"] for r in rows) / len(rows), 4) if rows else None,
            "median_steps": float(np.median(steps)) if rows else None,
            "gmean_steps": round(gmean(steps), 3) if rows else None,
            "gmean_switches": round(gmean([r["switches"] + 1 for r in rows]) - 1, 3) if rows else None}


def paired_ratio(by_arm, num, den, keep, rng):
    """Geometric-mean ratio num/den over pairs present in both arms, with a 95 percent pair bootstrap."""
    keys = sorted(k for k in by_arm[num] if k in by_arm[den] and keep(k))
    if not keys:
        return {"n_pairs": 0}
    d = np.array([math.log(by_arm[num][k]["steps"]) - math.log(by_arm[den][k]["steps"]) for k in keys])
    boots = np.exp(rng.choice(d, size=(BOOT, len(d)), replace=True).mean(axis=1))
    lo, hi = np.percentile(boots, [2.5, 97.5])
    return {"n_pairs": len(keys), "ratio": round(float(math.exp(d.mean())), 4), "ci95": [round(float(lo), 4), round(float(hi), 4)],
            "sd_log_ratio": round(float(d.std(ddof=1)), 4) if len(d) > 1 else None,
            "num_fewer": int((d < 0).sum()), "num_more": int((d > 0).sum()), "ties": int((d == 0).sum())}


def main(run_dir, out_path):
    rows = load(run_dir)
    rng = np.random.default_rng(20261130)
    arms = sorted({r["arm"] for r in rows})
    by_arm = {a: {key(r): r for r in rows if r["arm"] == a} for a in arms}
    oracle = {key(r): r["oracle"] for r in rows}
    complete = [k for k in oracle if all(k in by_arm[a] for a in arms)]
    out = {"run": run_dir, "episodes": len(rows), "arms": arms, "pairs_complete": len(complete),
           "pairs_incomplete": len(oracle) - len(complete), "by_arm": {}, "by_arm_stratum": {}, "ratios": {}}
    for a in arms:
        out["by_arm"][a] = describe([r for r in rows if r["arm"] == a and key(r) in complete])
        out["by_arm_stratum"][a] = {f"{lo}-{hi}": describe([r for r in rows if r["arm"] == a and key(r) in complete
                                                            and lo <= r["oracle"] <= hi]) for lo, hi in STRATA}
    if "discounted" in arms and "none" in arms:
        out["ratios"]["B_over_A_oracle_ge5"] = paired_ratio(by_arm, "discounted", "none", lambda k: oracle[k] >= 5, rng)
        out["ratios"]["B_over_A_oracle_1_4"] = paired_ratio(by_arm, "discounted", "none", lambda k: oracle[k] <= 4, rng)
        for lo, hi in STRATA:
            out["ratios"][f"B_over_A_{lo}_{hi}"] = paired_ratio(by_arm, "discounted", "none", lambda k, lo=lo, hi=hi: lo <= oracle[k] <= hi, rng)
    if "single_step" in arms and "none" in arms:
        out["ratios"]["S_over_A_all"] = paired_ratio(by_arm, "single_step", "none", lambda k: True, rng)
        s_rows = [r for r in rows if r["arm"] == "single_step"]
        out["tie_breaker"] = {"decisions_with_intent": sum(r["tie_active"] for r in s_rows),
                              "action_changed": sum(r["tie_changed"] for r in s_rows),
                              "real_steps": sum(r["steps"] for r in s_rows)}
    tol = {}
    if "B_over_A_oracle_ge5" in out["ratios"]:
        r1 = out["ratios"]["B_over_A_oracle_ge5"]["ratio"]
        tol["T1"] = {"value": r1, "pass": 0.60 <= r1 < 1.00}
        r2 = out["ratios"]["B_over_A_oracle_1_4"].get("ratio")
        tol["T2_descriptive"] = {"value": r2, "pass": r2 is not None and 0.85 <= r2 <= 1.15}
    if "S_over_A_all" in out["ratios"]:
        r3 = out["ratios"]["S_over_A_all"]["ratio"]
        tol["T3"] = {"value": r3, "pass": 0.85 <= r3 <= 1.15}
    if "heuristic" in arms and "discounted" in arms:
        lower = [s for s in out["by_arm_stratum"]["heuristic"]
                 if out["by_arm_stratum"]["heuristic"][s]["n"] and out["by_arm_stratum"]["heuristic"][s]["median_steps"]
                 < out["by_arm_stratum"]["discounted"][s]["median_steps"]]
        h_succ = out["by_arm"]["heuristic"]["success_rate"]
        mcts_succ = {a: out["by_arm"][a]["success_rate"] for a in MCTS if a in arms}
        tol["T4"] = {"strata_heuristic_median_lower": lower, "heuristic_success": h_succ, "mcts_success": mcts_succ,
                     "pass": len(lower) >= 3 and 0.78 <= h_succ <= 0.95 and all(v >= 0.95 for v in mcts_succ.values())}
    out["tolerance"] = tol
    out["within_tolerance"] = all(tol[t]["pass"] for t in ("T1", "T3", "T4") if t in tol) and all(t in tol for t in ("T1", "T3", "T4"))
    with open(out_path, "x") as f:
        json.dump(out, f, indent=1)
    print(json.dumps({"by_arm": out["by_arm"], "ratios": {k: v for k, v in out["ratios"].items()},
                      "tie_breaker": out.get("tie_breaker"), "tolerance": tol, "within_tolerance": out["within_tolerance"]}, indent=1))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
