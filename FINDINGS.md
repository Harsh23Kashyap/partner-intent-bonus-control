# Findings

Study: a same-bonus control for IntentMCTS in agent-to-agent Gnomes at Night, run in simulation on the released planner (arXiv 2410.18242v2, mhri_intent at commit `9e7c90b`). Scope: 405 of 17,519 evaluation-pool pairs, 1 trial each, on three 9 by 9 mazes (0000, 0001, 0002) that may not be the paper's.

Arms, all on the same pairs and seeds: A, No-Intent (no bonus). B, IntentMCTS, the paper's setting (bonus on the path the partner sends). C, the control: the same discounted bonus, strength and recompute times on the receiver's own belief-conditioned path, so it lacks the partner's private walls.

## Primary result: inconclusive

On 405 of 405 planned pairs:

- R, the ratio of geometric-mean steps of C over B, is 0.931. The 95 percent interval is 0.848 to 1.024 and the 90 percent interval 0.861 to 1.009 (pair bootstrap stratified by the 9 maze and band cells). The (maze, start cell) cluster bootstrap gives 0.845 to 1.027 and the same class.
- Class under the sealed decision table: "inconclusive: interval too wide". Reading: inconclusive.
  - Information target, a 95 percent interval above 1.00: not met.
  - Tie target, a 90 percent interval inside 0.90 to 1.11: not met. The lower end is 0.861.
  - The class "C fewer steps", a 95 percent interval below 1.00: not met. The upper end is 1.024.
- Floors held: 405 analysed pairs against a floor of 300, and 399 discordant pairs against a floor of 200. C took fewer steps on 221 pairs, more on 178 and the same number on 6. No pair failed. Sign-flip p 0.144.
- Precision: the 95 percent interval spans a factor of 1.208, inside the 1.22 target. So the interval was as narrow as planned, and it still crossed both 1.00 and the lower end of the tie margin, which leaves no class.

Evidence: `results/extension/analysis-run-1.json` (actual local execution). `validate/validate_extension.py` recomputed it into `results/extension-run-1-validation.json` (separately implemented local validation: 59 of 59 checks passed, 10 of 10 planted corruptions rejected, R 0.931088 with its own bootstrap at 0.8475 to 1.0247). `results/rerun.json` replayed it (clean rerun: 1,215 of 1,215 episodes identical, 99 field groups compared exactly, 0 differences).

## The control and the anchor

| Arm | Geometric-mean steps | Ratio to A (95 percent interval) | Holm-adjusted p | Successes within 1,000 steps |
|---|---:|---|---:|---|
| A, No-Intent | 80.4 | | | 405 of 405 |
| B, IntentMCTS | 70.5 | 0.877 (0.794 to 0.969) | 0.009 | 404 of 405 |
| C, own-path control | 65.6 | 0.816 (0.743 to 0.900) | 0.0002 | 402 of 405 |

- B and C both beat A under the protocol's rule (ratio below 1 with a Holm-adjusted p below 0.05). The validator's own sign-flip permutation gives Holm p 0.00995 for B over A and the same decisions.
- B beating A is the ordering the paper reports for IntentMCTS against No-Intent (Figure 2, from oracle length 5). Nothing here contradicts a published result, and the paper has no arm like C, so `sensitive_finding` stays false.
- Switches plus 1, geometric mean: A 31.2, B 26.0, C 23.7.
- Success differs between C and B on 4 pairs (C only on 1, B only on 3). The exact McNemar test needs 10, so it did not run.
- Cost on this laptop, 12 workers: 5,014.0 s of episode time for A, 4,116.2 s for B and 3,712.1 s for C, or 0.1005, 0.0927 and 0.0843 s per real step. Timing fields are outside the rerun comparison, so these carry the label actual local execution only.

## Descriptive breakdowns (no test)

- R by oracle band, 135 pairs each: 1.027 for 5 to 8, 0.935 for 9 to 12, 0.840 for 13 or more.
- R by maze, 135 pairs each: 1.052 for 0000, 0.846 for 0001, 0.907 for 0002. Leaving one maze out: 0.876 without 0000, 0.977 without 0001, 0.944 without 0002.
- The protocol tests none of these. The pattern over bands is not a finding.

Post hoc note, not a protocol class and not a reading: the 95 percent upper end, 1.024, lies below 1.153, the value `PROTOCOL.md` gives for R if C kept none of B's development gain over A.

## What was reproduced (baseline, before the seal)

Development pairs only (hash bucket 0 of 10, outside the evaluation pool), actual local execution, `BASELINE_FIDELITY.md`:

- Run 2: B over A was 0.867 (95 percent interval 0.772 to 0.973) on 288 pairs at oracle length 5 or more, inside the tolerance of 0.60 to 0.99 written before the run.
- Run 1, 96 pairs: Single-Step-Intent over No-Intent was 1.064, inside 0.85 to 1.15. The single-step tie-breaker changed the chosen move 0 times in the 10,379 of 10,661 real steps that had an intent of two or more cells (authored diagnostic), so that arm played as No-Intent.
- Run 1: the heuristic's median steps were below IntentMCTS's in 4 of 4 oracle strata, with 85 of 96 successes against 96 of 96 for each MCTS arm.

## What failed

- The primary comparison met neither the information target nor the tie target, so it reads as inconclusive.
- Baseline run 1 at 72 pairs put B over A at 1.086 (0.867 to 1.364), the wrong side of 1. The follow-up fixed before run 2 (288 pairs) replaced it.
- The first, unreceipted stage 5 test played 4 evaluation-pool pairs, checking only equality with upstream. Those 4 pairs were removed from the pool (`results/exposure-ledger.md`).
- No evaluation episode failed, no budget guard tripped (`stopped_by` null) and no amendment was written.

## Methods notes from the validator

`PROTOCOL.md` stays sealed. Its wording is less exact than the sealed code in three places:

1. It does not spell out the split-bucket hash string. The validator read the string from the definition lines of `src/coordexp/cohort.py` as text, without importing it.
2. It gives the seed as `sha256("eval-seed|maze|start|goal|0")` mod 2^31 minus 1. The sealed seeds take the first 8 bytes of that digest before the modulus. All 405 sealed seeds match that reading, and the whole-digest reading matches 0 of 405.
3. It does not define the oracle length. The sealed values are moves plus switches with player 0 in control first, from upstream `shortest_path_with_turns`. A separate breadth-first search gave the same length on all 17,519 pool pairs.

## Limits

- Self-play in simulation: both players run the released planner with the same intent rule, at the paper's 100 MCTS iterations per real step. Nothing here bears on the paper's user study, and other search budgets were not run.
- Scale: 405 of 17,519 pool pairs, 1 trial per pair against the paper's 10, oracle length 5 or more only, and three mazes that may not be the paper's. The pool is buckets 1 to 9 of the 19,440 ordered pairs on those mazes, minus the 4 exposed pairs.
- Power: 405 pairs detect R of 1.151 or 0.869 with 80 percent power at the development spread (SD of the paired log ratio 1.01; the evaluation gave 0.983). If R were exactly 1, this cohort would show a tie with probability about 0.34 (`PROTOCOL.md`), so an inconclusive result was the more likely outcome under equality. A tie inside 0.90 to 1.11 with 80 percent power needs about 794 pairs (normal approximation at SD 1.01).
- The control still learns about the partner's walls: all three arms use the paper's memory module, which updates a belief from the partner's observed moves. The contrast measures what the intent message adds beyond that belief, not partner information against none.
- Three mazes are too few to resample. R ranges from 0.846 to 1.052 across them; that spread is reported, not modelled.
- The validator is a separate agent that imports no producer code, but it read the stage 9 notes with the headline ratios before it was written. It recomputed every value from the raw files before comparing. This is separate context, not independent replication.

## Unrun

None of these has a runnable command yet. Each changes a sealed file or the cohort, so it needs `AMENDMENT-1.md` and a new seal first (`PROTOCOL.md`, Failure handling), and its results would be exploratory.

- More than 1 trial per pair, or a cohort near 794 pairs that could show a tie.
- Maze-rule sensitivity on the other 9 by 9 layouts.
- Per-switch measures the sealed code does not log: the disagreement moderator, intent-cell revisits and the belief Brier score.
- Other MCTS budgets than 100 iterations per real step.
