"""Discriminating-power check on development episodes only.

Resamples development pairs to ask how often a cohort of n pairs would show B below A with a 95 percent
interval that excludes 1, and how many pairs a 90 percent interval inside a ratio margin of 0.95 to 1.05
needs if the paired spread of log steps matches what the development run shows.

python scripts/power_dev.py results/baseline/run-1 results/dev/discriminating-power.json
"""
import json
import math
import sys

import numpy as np

SIZES = (25, 50, 100, 200, 400)
SIMS = 2000
MARGIN = math.log(1.05)


def main(run_dir, out_path):
    with open(f"{run_dir}/episodes.jsonl") as f:
        rows = [json.loads(line) for line in f if line.strip()]
    k = lambda r: (r["maze"], tuple(r["start"]), tuple(r["goal"]), r["trial"])
    a = {k(r): r for r in rows if r["arm"] == "none"}
    b = {k(r): r for r in rows if r["arm"] == "discounted"}
    keys = sorted(x for x in a if x in b and a[x]["oracle"] >= 5)
    d = np.array([math.log(b[x]["steps"]) - math.log(a[x]["steps"]) for x in keys])
    rng = np.random.default_rng(7)

    def power(diffs):
        out = {}
        for n in SIZES:
            sims = rng.choice(diffs, size=(SIMS, n), replace=True)
            upper = sims.mean(axis=1) + 1.96 * sims.std(axis=1, ddof=1) / math.sqrt(n)
            out[str(n)] = round(float((upper < 0).mean()), 4)
        return out

    sd = float(d.std(ddof=1))
    # same spread, centre moved to the paper's ratio of about 0.81 at oracle length 10 (Figure 2 medians)
    shifted = d - d.mean() + math.log(0.81)
    n_equiv = math.ceil((1.645 * sd / MARGIN) ** 2)
    out = {"source": run_dir, "pairs_oracle_ge5": len(keys), "mean_log_ratio_B_over_A": round(float(d.mean()), 4),
           "ratio_B_over_A": round(math.exp(d.mean()), 4), "sd_log_ratio": round(sd, 4),
           "power_ci_excludes_1_by_n_observed": power(d), "power_ci_excludes_1_by_n_if_ratio_0.81": power(shifted),
           "sims_per_n": SIMS,
           "pairs_for_90ci_within_0.95_1.05_if_true_ratio_1": n_equiv,
           "mde_ratio_at_80pct_power_by_n": {str(n): round(math.exp(-(1.96 + 0.84) * sd / math.sqrt(n)), 4) for n in SIZES},
           "method": "resample development pairs with replacement; normal-approximation 95% CI of the mean paired log ratio"}
    with open(out_path, "x") as f:
        json.dump(out, f, indent=1)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
