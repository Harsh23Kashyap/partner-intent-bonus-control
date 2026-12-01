# Substance

## What an expert learns

In the released IntentMCTS simulation, the same path bonus built from the receiver's own belief, with no message about the partner's private walls, also beat No-Intent (0.816 of its steps, 95 percent interval 0.743 to 0.900, on 405 pairs) and landed at 0.931 of IntentMCTS's steps (0.848 to 1.024), so beating No-Intent does not by itself show that the partner's information is what helps, and these 405 pairs did not separate a tie from an own-path advantage.

## Strongest objection

The control is not free of partner information. All three arms keep the paper's memory module, which updates a belief about the partner's walls from the partner's observed moves, and the control plans its own path through that belief. So the study tests the intent message against what the receiver already infers by watching, not partner information against none.

Answer: that is the contrast the paper's attribution needs. The paper credits the multi-step intent message, and No-Intent keeps the same memory module, so the belief is common to every arm and only the message differs between B and C. The objection does narrow the wording: the result is about the message's private-wall content at 100 iterations in self-play, and the package says so (`FINDINGS.md`, Limits).

A second objection, on power: if the two arms were equal, this cohort would show a tie with probability about 0.34 (`PROTOCOL.md`), so "inconclusive" was the likely outcome under equality. The package reports the result as inconclusive, claims no tie and no own-path advantage, and lists the larger cohort (about 794 pairs for 80 percent power on the 0.90 to 1.11 margin) as unrun.

## Auditor verdict

Accepted, not thin. Stage 17, fourth pass, 1 December 2026, by a fresh auditor; nothing above this heading was edited in this pass.

- The lesson is not trivial. The paper credits the gain over No-Intent to the multi-step intent message, and none of its arms separates the partner's information from a goal-directed bonus for a 100-iteration search. Here a bonus with no partner message also beat No-Intent (0.816 of its steps, Holm p 0.0002), beside IntentMCTS's 0.877 (Holm p 0.00945). The paper's comparison alone therefore does not support the attribution, and arm C is the ablation it lacks.
- Every number in the lesson is in `results/extension/analysis-run-1.json`. The validator recomputes them, the clean rerun reproduced them, and my own script recomputes 0.9311 and 0.8162 from `results/extension/run-1/episodes.jsonl`, with a stratified bootstrap of my own (0.8488 to 1.0217) within 0.01 of the reported 95 percent interval.
- The primary endpoint is inconclusive, and the lesson claims neither a tie nor an own-path advantage: it says the 405 pairs did not separate the two.
- Both objections are answered inside the package's scope. The memory module is common to all three arms, so B and C differ only in the message, and the answer limits the claim to the message's content at 100 iterations in self-play. The power objection is answered by reporting the result as inconclusive and listing the larger cohort (about 794 pairs) as unrun.
- The scope limits are beside the headline on the first screen of the site: 1 trial per pair and three mazes that may not be the paper's (C3), and the cohort rule (C18).
