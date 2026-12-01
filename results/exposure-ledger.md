# Exposure ledger

What any agent saw before the protocol seal. The evaluation pool is every ordered start and goal pair on mazes 0000, 0001 and 0002 whose bucket in `src/coordexp/cohort.py` is 1 to 9. Development work uses bucket 0 only.

| When (30 Nov 2026, IST) | Who | What ran or was read | Pairs | What was seen |
|---|---|---|---|---|
| before 23:06 | stages 1 to 4 | The paper, its figures and the code. No episode ran. | none | Reported values only |
| 23:14 | stage 5 | First run of `tests/test_episode.py`, not receipted. Arms none, discounted, single_step and heuristic on 3 pairs and self_plan on 1 pair, seeds 12345, 777 and 99. | 4 pairs later found to sit in the evaluation pool: maze 0000 (0,0) to (0,2) and (0,0) to (0,3); maze 0001 (4,4) to (4,6); maze 0002 (8,8) to (7,8) | Pass or fail of equality with the upstream functions only (15 passed). No step, switch or success value was printed or stored. The tests now use development pairs. Stage 8 should drop these 4 pairs from the evaluation cohort. |
| 23:16 | stage 5 | `cohort.is_dev` and `episode.oracle_length` on the 4 pairs above and on 9 short development pairs | the same 4, plus 9 development pairs | Bucket membership and oracle lengths (1 to 6). No episode outcome. |
| 23:18 | stage 5 | Receipted test run (`receipt-tests.json.gz`), now on 4 development pairs | development only | 16 passed |
| 23:19 | stage 5 | Timing preflight (`results/baseline/preflight`), arms none, discounted, single_step, self_plan and heuristic | 6 development pairs, oracle 5 to 12 | Seconds and step counts of all 30 episodes, read for timing. This includes 6 self_plan (arm C) episodes, so C's steps on 6 development pairs have been seen: 16 to 160 steps. |
| 23:22 | stage 6 | Baseline run 1 (`results/baseline/run-1`), arms none, discounted, single_step and heuristic | 96 development pairs | Full summaries (`summary-run-1.json`): steps, switches, success, ratios, tie-breaker counts. No self_plan episode. |
| 23:26 | stage 6 | Baseline run 2 (`results/baseline/run-2`), arms none and discounted | 288 development pairs, 72 of them repeated from run 1 | Full summaries (`summary-run-2.json`), the determinism comparison and the power check (`results/dev/`). No self_plan episode. |
| 23:46 to 23:51 | stage 8 | `scripts/make_eval_cohort.py` computed bucket membership and oracle lengths for all 17,519 evaluation-pool pairs and wrote `results/eval-cohort.json` (405 pairs with seeds). `tests/test_evaluation.py` recomputed oracle lengths for those 405. The new tests use synthetic records and development pairs only. | 17,519 pool pairs, no episode | Oracle lengths and cell counts only. No episode was played and no outcome exists. |
