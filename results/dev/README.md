# Discriminating-power check (development slice only)

Question: can the paired design (same pair, same seed, ratio of geometric-mean steps, pair bootstrap) show the paper's ordering, IntentMCTS (B) below No-Intent (A), at the scale this laptop can run? Inputs are the baseline episodes; no new episode ran for this check. Actual local execution of `scripts/power_dev.py`.

| Source | Pairs, oracle 5 or more | B over A | SD of paired log ratio |
|---|---|---|---|
| `discriminating-power-run-1.json` (run 1) | 72 | 1.086 | 0.990 |
| `discriminating-power-run-2.json` (run 2) | 288 | 0.867 | 1.009 |

From run 2, by resampling its pairs (2,000 simulated cohorts per size):

| Cohort pairs | Power for a 95 percent interval below 1, at the observed 0.867 | Same, if the true ratio were the paper's 0.81 | Ratio detectable with 80 percent power |
|---|---|---|---|
| 100 | 0.303 | 0.542 | 0.754 |
| 200 | 0.516 | 0.830 | 0.819 |
| 400 | 0.820 | 0.988 | 0.868 |

Result: at 288 pairs the design shows the ordering with an interval that excludes 1 (0.772 to 0.973). At 72 pairs it did not. A 90 percent interval inside the proposed margin of 0.95 to 1.05 would need about 1,158 pairs per comparison if the true ratio were 1, which is more than the 4-hour cap allows (about 410 pairs for three arms). Stage 8 has to widen the margin or report a tie as inconclusive. These numbers assume the C over B comparison has the same paired spread as B over A, which is untested.
