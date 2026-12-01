# Baseline fidelity

Sections Reported, Ours and Tolerance were written on 30 Nov 2026 before any baseline or preflight episode ran. The Verdict was added after the run.

## Reported

The paper's simulation result is Figure 2 (page 6) of arXiv 2410.18242v2, with the success rates in the text beside it (page 6). Values are the stage 3 reading of the source figure PDFs, so they are approximate:

- Setting: three unnamed 9 by 9 mazes, all 6,480 ordered start and goal pairs per maze, 10 trials each, a cap of 1,000 steps, 100 MCTS iterations per real step.
- R1, IntentMCTS against No-Intent. Equal medians up to oracle length 4. From length 5 IntentMCTS has fewer steps and fewer switches. At length 10 the medians are about 10^1.82 and 10^1.91 steps, a ratio near 0.81.
- R2, Single-Step-Intent against No-Intent. The boxes look the same at every oracle length, for steps and for switches.
- R3, the heuristic. Lower median steps than all three MCTS methods at every oracle length from 4 to 18 (about 19 steps at length 10), an upper tail that reaches the cap, and 88 percent success against over 99 percent for the MCTS methods.
- Table 1 (page 7) gives 44.21 geometric-mean steps for IntentMCTS over all trials. No-Intent is not in Table 1, so no pooled ratio against it is reported.

## Ours

- Code: the released planner at commit `9e7c90b`, called through `src/coordexp/episode.py`. That loop copies `run_mcts` and `run_shortest_path` and adds per-episode seeding of Python `random` and NumPy. `tests/test_episode.py` checks that it returns the same steps, success and switches as the upstream functions on 9 seeded MCTS episodes and 3 heuristic episodes.
- Mazes: 0000, 0001 and 0002, the first three entries of the environment's default `train_mazes` list. The paper does not name its three, so the maze set is a known difference.
- Pairs: the development slice only, meaning ordered pairs whose sha256 bucket is 0 of 10 (`src/coordexp/cohort.py`). Within it, 8 pairs per maze in each oracle-length stratum (1 to 4, 5 to 8, 9 to 12, 13 to 21), chosen by a second hash: 96 of the paper's 19,440 pairs (0.5 percent), 1 trial each against the paper's 10. 72 of the 96 have oracle length 5 or more.
- Budget guard: the run stops after 20 minutes of wall time. Pairs missing any arm are then left out of the paired ratios and counted in the Verdict.
- Seeds: every arm gets the same seed for the same pair and trial. The paper set no seed.
- Oracle length: `shortest_path_with_turns` from the release with switch cost 1 and player 0 in control first, which matches the definition in Section 5.2.
- Arms in the baseline: No-Intent (A), IntentMCTS (B), Single-Step-Intent (S) and the heuristic (H). The extension arm C runs only in the timing preflight.
- Runtime: Python 3.11.15, numpy 1.26.4, gymnasium 0.29.1, matplotlib 3.9.2 (`environment/uv.lock`). The paper does not state versions.

## Tolerance

Stated before running. The baseline is judged on the paper's qualitative ordering, not on exact values, because the mazes, seeds and versions differ.

- T1 (from R1): over pairs with oracle length 5 or more, the paired ratio of geometric-mean steps B over A is below 1.00. A ratio from 0.60 to 0.99 is within tolerance. Below 0.60 is a discrepancy in size. 1.00 or above is a discrepancy in direction. The bootstrap interval is reported, but at this sample size it is not expected to exclude 1, so it does not decide T1.
- T2 (from R1): over pairs with oracle length 1 to 4, the ratio B over A lies between 0.85 and 1.15.
- T3 (from R2): over all pairs, the ratio S over A lies between 0.85 and 1.15.
- T4 (from R3): the heuristic's median steps are below B's median in at least 3 of the 4 strata. Heuristic success is between 78 and 95 percent, and success for each MCTS arm is at least 95 percent.
- Result: within tolerance if T1, T3 and T4 hold. T2 is descriptive. If T1 fails in direction, the discrepancy is investigated before any protocol is written: more pairs, then the maze rule, then a decision to make the difference the finding (plan section 5.8) or to change paper.

## Verdict

### Run 1

`results/baseline/run-1`: 96 development pairs, 4 arms, 384 episodes, all complete, 229 s wall on 12 workers (receipt `receipt-run-1.json.gz`, summary `summary-run-1.json`). Actual local execution.

| Check | Measured | Tolerance | Result |
|---|---|---|---|
| T1, B over A, oracle 5 or more | 1.086 (95 percent pair bootstrap 0.867 to 1.364). B took fewer steps in 33 of 72 pairs, more in 39 | 0.60 to 0.99 | fails in direction |
| T2, B over A, oracle 1 to 4 | 0.874 (0.535 to 1.346), 10 of 24 pairs tied | 0.85 to 1.15 | within (descriptive) |
| T3, S over A, all pairs | 1.064 (0.830 to 1.364) | 0.85 to 1.15 | within |
| T4, heuristic | median steps below B's in 4 of 4 strata (5.5 against 6.5, 12.0 against 62.0, 18.0 against 90.5, 27.0 against 122.0). Success 85 of 96 (88.5 percent). Each MCTS arm 96 of 96 | 3 of 4 strata; 78 to 95 percent; 95 percent or more | within |

B over A by stratum: 1.348 for oracle 5 to 8 (0.885 to 2.017), 0.976 for 9 to 12 (0.670 to 1.433) and 0.972 for 13 to 21 (0.670 to 1.409), 24 pairs each. The paper's ratio near 0.81 at length 10 lies inside the 9 to 12 interval and below the pooled one.

Single-step tie-breaker (idea 6, authored diagnostic): in the single-step arm, 10,379 of 10,661 real steps had an intent of two or more cells, and the tie-breaker changed the chosen action 0 times. The single-step arm played as No-Intent with its own random stream, which accounts for R2.

Run 1 is not within tolerance, so the rule above applies. Before run 2 started, this follow-up was fixed: arms A and B only, 32 development pairs per maze in each of the strata 5 to 8, 9 to 12 and 13 to 21 (288 pairs, of which the 72 from run 1 repeat with the same seeds), the same tolerances, and a check that the repeated pairs give identical results.

After run 1, three files had comment-only edits: `src/coordexp/cohort.py`, `scripts/run_baseline.sh` and `scripts/run_investigate.sh`. The receipts keep the hashes of the versions that ran. Run 2 had already started and loaded its modules before the edit.

### Run 2

`results/baseline/run-2`: 288 development pairs at oracle length 5 or more, arms A and B, 576 episodes, all complete, 576 s wall on 12 workers (receipt `receipt-run-2.json.gz`, summary `summary-run-2.json`). Actual local execution.

- Determinism: the 144 episodes that repeat run 1 (72 pairs, 2 arms, same seeds) gave identical steps, success, switches and tie counts (`determinism-run-1-run-2.json`).
- T1: B over A is 0.867 (95 percent pair bootstrap 0.772 to 0.973). B took fewer steps in 148 of 288 pairs, more in 136, and tied in 4. Within tolerance.
- By stratum: 0.873 for oracle 5 to 8 (0.685 to 1.119), 0.838 for 9 to 12 (0.707 to 0.993) and 0.891 for 13 to 21 (0.743 to 1.069), 96 pairs each. The paper's figure of about 0.81 at length 10 lies inside the 9 to 12 interval.
- Success: A 288 of 288, B 287 of 288 (one episode hit the 1,000-step cap at oracle 13 to 21).

### Decision

Within tolerance: T1 from run 2, T3 and T4 from run 1. T1 was looked at twice. The second look was the follow-up fixed before run 2 started, and run 2 contains run 1's 72 pairs, so the 288-pair figure supersedes the 72-pair one rather than adding to it. At 72 pairs the ratio sat on the wrong side of 1 with an interval of 0.867 to 1.364, which shows how noisy this endpoint is at small n. No sensitive finding: the released planner reproduces the paper's ordering here (IntentMCTS below No-Intent, Single-Step equal to No-Intent, the heuristic lower in median steps and in success). It holds on 312 of the paper's 19,440 pairs (1.6 percent) at 1 trial per pair against 10, on three mazes that may not be the paper's.
