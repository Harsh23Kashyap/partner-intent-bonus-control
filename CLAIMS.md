# Claims

Every sentence and number planned for the site or the email, with its evidence. `claims.json` holds the same claims in machine form, and the site build checks displayed numbers against its `display_values`. A sentence added to the site or the email later needs a claim here first.

Pointers are file paths, with a JSON pointer or a heading after `#`. Labels follow the package's evidence vocabulary.

## C1

Does IntentMCTS take fewer steps than No-Intent because of the partner's private wall information in its intent, or because any goal-directed path bonus helps a 100-iteration search?

- Label: locally frozen
- Used on: site, email
- Evidence: `PROTOCOL.md#Question`; `results/freeze.json`
- Display values: 100

## C2

The control keeps IntentMCTS's bonus, its strength and its recompute times, and swaps the partner's path for the receiver's own belief-conditioned path to the goal.

- Label: locally frozen
- Used on: site, email
- Evidence: `PROTOCOL.md#Hypothesis`; `PROTOCOL.md#Control`; `results/freeze.json`
- Display values: none

## C3

In simulation, on 405 of 17,519 evaluation-pool pairs, 1 trial each, on three 9 by 9 mazes that may not be the paper's, the control took 0.931 times IntentMCTS's steps (95 percent interval 0.848 to 1.024).

- Label: clean rerun
- Used on: site, email
- Evidence: `results/extension/analysis-run-1.json#/primary/ratio`; `results/extension/analysis-run-1.json#/primary/ci95`; `results/extension/analysis-run-1.json#/pairs_analysed`; `results/eval-cohort.json#/pool_pairs`; `results/extension-run-1-validation.json#/recomputed/ratios/C_over_B`; `results/rerun.json#/matched`
- Display values: 405, 17,519, 1, 9, 0.931, 95, 0.848, 1.024

## C4

The 95 percent interval includes 1.00 and the 90 percent interval, 0.861 to 1.009, reaches below the tie margin of 0.90 to 1.11, so under the sealed decision table the result is inconclusive: it shows neither that the partner's information helps nor that the two arms tie.

- Label: clean rerun
- Used on: site, email
- Evidence: `results/extension/analysis-run-1.json#/primary_class`; `results/extension/analysis-run-1.json#/reading`; `results/extension/analysis-run-1.json#/primary/ci90`; `results/extension-run-1-validation.json#/recomputed/class`; `results/extension-run-1-validation.json#/recomputed/reading`; `PROTOCOL.md#Analysis plan`
- Display values: 95, 1.00, 90, 0.861, 1.009, 0.90, 1.11

## C5

Both bonus arms took fewer steps than No-Intent: IntentMCTS 0.877 times its steps (95 percent interval 0.794 to 0.969) and the control 0.816 times (0.743 to 0.900), each with a Holm-adjusted p below 0.05.

- Label: clean rerun
- Used on: site, email
- Evidence: `results/extension/analysis-run-1.json#/ratios/B_over_A`; `results/extension/analysis-run-1.json#/ratios/C_over_A`; `results/extension/analysis-run-1.json#/holm_p`; `results/extension/analysis-run-1.json#/beats_A_holm`; `results/extension-run-1-validation.json#/recomputed/holm_p`
- Display values: 0.877, 95, 0.794, 0.969, 0.816, 0.743, 0.900, 0.05

## C6

Geometric-mean steps per episode: No-Intent 80.4, IntentMCTS 70.5, control 65.6.

- Label: clean rerun
- Used on: site
- Evidence: `results/extension/analysis-run-1.json#/by_arm/none/gmean_steps`; `results/extension/analysis-run-1.json#/by_arm/discounted/gmean_steps`; `results/extension/analysis-run-1.json#/by_arm/self_plan/gmean_steps`; `results/extension-run-1-validation.json#/recomputed/by_arm`
- Display values: 80.4, 70.5, 65.6

## C7

Success within 1,000 steps: No-Intent 405 of 405, IntentMCTS 404 of 405, control 402 of 405.

- Label: clean rerun
- Used on: site
- Evidence: `results/extension/analysis-run-1.json#/by_arm/none/successes`; `results/extension/analysis-run-1.json#/by_arm/discounted/successes`; `results/extension/analysis-run-1.json#/by_arm/self_plan/successes`; `results/extension-run-1-validation.json#/recomputed/by_arm`
- Display values: 1,000, 405, 404, 402

## C8

Steps differed between the control and IntentMCTS on 399 of the 405 pairs: the control took fewer on 221 and more on 178.

- Label: clean rerun
- Used on: site
- Evidence: `results/extension/analysis-run-1.json#/primary/discordant_pairs`; `results/extension/analysis-run-1.json#/primary/num_fewer`; `results/extension/analysis-run-1.json#/primary/num_more`; `results/extension-run-1-validation.json#/recomputed/discordant_pairs`
- Display values: 399, 405, 221, 178

## C9

Before the seal, on 288 development pairs kept out of the evaluation pool, IntentMCTS took 0.867 times No-Intent's steps (95 percent interval 0.772 to 0.973), the direction the paper reports.

- Label: actual local execution
- Used on: site
- Evidence: `results/baseline/summary-run-2.json#/ratios/B_over_A_oracle_ge5`; `BASELINE_FIDELITY.md#Run 2`; `BASELINE_FIDELITY.md#Reported`
- Display values: 288, 0.867, 95, 0.772, 0.973
- Note: The direction is read from the paper's Figure 2 (page 6); the ratio is ours and was not part of the clean rerun.

## C10

In the paper's Single-Step-Intent arm, the tie-breaker changed the chosen move 0 times in 10,379 steps that had an intent of two or more cells, on 96 development pairs.

- Label: authored diagnostic
- Used on: site
- Evidence: `results/baseline/summary-run-1.json#/tie_breaker`; `BASELINE_FIDELITY.md#Run 1`
- Display values: 0, 10,379, 96

## C11

A separately written validator, importing none of the study's code, recomputed the cohort, seeds, ratios, intervals and class from the raw episode files: 59 of 59 checks passed and it rejected 10 of 10 planted corruptions.

- Label: separately implemented local validation
- Used on: site
- Evidence: `results/extension-run-1-validation.json#/passed`; `results/extension-run-1-validation.json#/checks`; `results/extension-run-1-validation.json#/corruption_tests`; `validate/validate_extension.py`
- Display values: 59, 10
- Note: Separate context, not independent replication; the validator had read the headline ratios before it was written.

## C12

A clean rerun in a fresh environment with caches disabled replayed all 1,215 episodes with identical outcomes and an identical analysis, timing fields aside.

- Label: clean rerun
- Used on: site
- Evidence: `results/rerun.json#/matched`; `results/rerun.json#/differences`; `results/rerun.json#/info/episodes`; `results/rerun.json#/excluded_fields`
- Display values: 1,215

## C13

This is self-play in simulation with the released planner at 100 MCTS iterations per step, 1 trial per pair against the paper's 10; it says nothing about the paper's user study.

- Label: locally frozen
- Used on: site, email
- Evidence: `PROTOCOL.md#Question`; `PROTOCOL.md#Methods`; `PROTOCOL.md#Unrun`; `results/extension/run-1/plan.json`; `GAP.md#Demonstrated`
- Display values: 100, 1, 10
- Note: The paper's 10 trials per pair is read from the paper (Section 5, Figure 2).

## C14

All three arms keep the paper's memory module, which learns about the partner's walls from its observed moves, so the comparison measures what the intent message adds beyond that belief.

- Label: locally frozen
- Used on: site
- Evidence: `PROTOCOL.md#Methods`; `PROTOCOL.md#Control`; `GAP.md#Demonstrated`
- Display values: none

## C15

At 405 pairs a true tie would show as a tie with probability about 0.34, so an inconclusive result was the more likely outcome if the two arms were equal.

- Label: locally frozen
- Used on: site
- Evidence: `PROTOCOL.md#Analysis plan`
- Display values: 405, 0.34

## C16

Not run: more than 1 trial per pair, other 9 by 9 mazes, other search budgets, and the per-switch measures the sealed code does not log.

- Label: unrun
- Used on: site
- Evidence: `PROTOCOL.md#Unrun`; `FINDINGS.md#Unrun`
- Display values: 1, 9

## C17

On this laptop the control cost 0.0843 s per real step, against 0.0927 s for IntentMCTS and 0.1005 s for No-Intent.

- Label: actual local execution
- Used on: site
- Evidence: `results/extension/analysis-run-1.json#/by_arm/self_plan/seconds_per_step`; `results/extension/analysis-run-1.json#/by_arm/discounted/seconds_per_step`; `results/extension/analysis-run-1.json#/by_arm/none/seconds_per_step`
- Display values: 0.0843, 0.0927, 0.1005
- Note: Timing fields are excluded from the rerun comparison and depend on machine load.

## C18

The 405 pairs follow the sealed cohort rule: pool pairs with an oracle length of 5 or more, 45 per maze and length band, picked by a hash of maze, start and goal before the evaluation run.

- Label: locally frozen
- Used on: site, email
- Evidence: `PROTOCOL.md#Evaluation cohort`; `results/freeze.json`; `results/eval-cohort.json#/per_cell`; `results/eval-cohort.json#/eligible_by_cell`; `results/extension-run-1-validation.json#/checks/14`; `results/extension-run-1-validation.json#/checks/17`
- Display values: 405, 5, 45
- Note: The validator recomputed the eligible pairs per maze and band and the 45 smallest eval-pick hashes per cell (checks 14 and 17 of the validation record). Added after the audit (`AUDIT.md` R4) so the site and the email say how the 405 pairs were chosen.

## Kept out of the claims

- The post hoc comparison of the 95 percent upper end, 1.024, with 1.153 (`FINDINGS.md`). It is not a protocol class, so it does not go on the site or in the email.
- The breakdowns by oracle band and by maze. They are descriptive, untested and stay in `FINDINGS.md`.
- The figure of about 1,158 pairs for the dropped 0.95 to 1.05 margin. It is a lower bound, and 80 percent power for that margin needs about 3,700 pairs.
