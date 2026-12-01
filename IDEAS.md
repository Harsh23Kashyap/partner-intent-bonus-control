# Extension ideas

All ideas are `proposed` and `unrun`. Costs assume the released planner (100 iterations per real step, no tree reuse) on a CPU; per-episode time is still unmeasured, so every cost below waits on the stage 5 timing preflight.

## Candidates

1. Information or shaping: a same-bonus, no-information control (assumption ablation). Add an arm that keeps the discounted bonus but builds the path from the receiver's own maze and belief, so it carries no partner information (weakness 1 in `GAP.md`). Mechanism: the bonus either transmits the partner's private walls or densifies a sparse reward for a budget-starved search. Cost: one extra arm, a few lines in the runner. Chosen.
2. Search-budget sweep (fixed-budget evaluation). Run No-Intent and IntentMCTS at 100 and 400 iterations. If the bonus mainly helps a starved search, its gain should shrink as the budget grows; if it carries information, the gain should stay. Cost: four times the CPU per step at 400 iterations, so it is a secondary measure only if the preflight leaves room.
3. Wrong or stale intent (contradictory evidence). Send the partner's path computed for the previous goal, or computed with its walls mirrored, and measure whether IntentMCTS falls below No-Intent. The bonus is bounded by the step cost, so the planner may ignore a bad intent, or a bad intent may still steer its rollouts. Cost: one arm per corruption.
4. Belief update as written against eq. (5) (reproduction fidelity). Compare the code's c- (eq. (5) with roles exchanged), eq. (5) solved for c- with c+ = 3, and plain counting (c+ = c- = 1). Measure the Brier score of the final belief against the partner's true walls, then steps. Cost: three arms; the belief score needs no extra episodes.
5. Bonus consumption (failure taxonomy). Pay each intent cell once and in order, then count revisits of intent cells in each arm. This tests whether the cost-neutral last intent cell (bonus 1 against the step cost of 1) makes the planner loiter. Cost: one arm plus a revisit counter.
6. How often the single-step tie-breaker fires (authored diagnostic). Log every root decision in the single-step arm and count the times the tie-breaker changes the action. This predicts Figure 2's overlap of Single-Step and No-Intent. Cost: logging only; it can share the baseline runs.
7. Why the heuristic fails (failure taxonomy with an independent oracle). Classify the heuristic's capped episodes as control ping-pong at one cell, random-action loops or belief lock-in, with the two-maze optimum from `shortest_path_with_turns` as the oracle. Cost: heuristic episodes are cheap.
8. Heuristic first, IntentMCTS on deadlock (integration). The heuristic has the lower median steps but fails 12 percent of trials, so a planner that hands over to IntentMCTS after k switches at one cell might keep both strengths. Cost: one arm; it is an engineering result more than a scientific one.

Ranking for this package: idea 1 tests the paper's central claim with one cheap arm and has three outcomes that can be told apart. Idea 2 sharpens the same question but costs about four times as much per step. Idea 6 is free and belongs in the baseline stage. Ideas 3 and 4 are good follow-ups, and ideas 7 and 8 do not test the paper's mechanism.

## Novelty check

Searched on 30 Nov 2026, about 15 minutes.

- Semantic Scholar, citations of arXiv:2410.18242 (https://api.semanticscholar.org/graph/v1/paper/arXiv:2410.18242/citations) returned 7 records:
  - IG-MCTS, https://arxiv.org/abs/2502.01857, listed twice under its two titles (the other is "Learning Human Perception Dynamics for Informative Robot Communication").
  - GenCoord, https://arxiv.org/abs/2608.22055
  - "Design Principles for Human-Agent Interaction", https://arxiv.org/abs/2606.20630
  - "From Control to Foresight: Simulation as a New Paradigm for Human-Agent Collaboration", https://arxiv.org/abs/2603.11677
  - POrTAL, https://arxiv.org/abs/2512.06002
  - "Survival Games: Human-LLM Strategic Showdowns under Severe Resource Scarcity", https://arxiv.org/abs/2505.17937
- arXiv API searches (https://export.arxiv.org/api/query):
  - `all:"Gnomes at Night"` returned 2 records, this paper and its IJCAI 2024 predecessor.
  - `shared control` + `incomplete information` + `intent` in abstracts returned the same 2.
  - `intent` + `reward shaping` + `tree search` returned 0.
  - `intention sharing` + `communication` + `ablation` returned 0.
- Two Semantic Scholar keyword searches returned HTTP 429 (rate limit) and are unrun. Command to repeat: `curl -sS "https://api.semanticscholar.org/graph/v1/paper/search?query=communicated+intent+reward+shaping+Monte+Carlo+tree+search+cooperative+agent&fields=title,year,venue,externalIds&limit=10"`.

The five closest papers, read at abstract level:

1. Chen, Fried, Topcu, IJCAI 2024, https://arxiv.org/abs/2405.14173. The single-step predecessor: natural language mapped to flags, and asymmetric information-set MCTS with flag exchange. Intent breaks ties there too. It has no bonus to ablate.
2. Chen, Zhu, De Giacomo, Topcu, https://arxiv.org/abs/2409.12397. It coordinates without messages, reading partner action sequences as intent, and reports results close to coordinating by direct communication. That bears on how much a message adds beyond observed moves, but the method is a transducer, not reward augmentation.
3. Chen, Zhao, Chinchali, Topcu, IG-MCTS, https://arxiv.org/abs/2502.01857 (AAMAS 2026). The same authors' next step: the robot plans which camera views to share, using a learned model of human perception. Different problem; the bonus question is not revisited.
4. Zhu, He, Yuan, Liang, GenCoord, https://arxiv.org/abs/2608.22055. It cites this paper. LLM agents exchange skill-path commitments, and a full-key JSON control shows that the amount generated matters even when messages are structured. That is a content control for messages, but there is no planner and no shaping arm.
5. Lowe, Foerster, Boureau, Pineau, Dauphin, https://arxiv.org/abs/1903.05168 (AAMAS 2019). Agents can appear to communicate while the messages do not affect the partner; the paper recommends causal ablations. The chosen control is that kind of ablation, applied to a planning agent's reward bonus.

Verdict: no source found tests IntentMCTS, or a similar intent bonus, against a same-bonus arm without partner information. The general logic of separating what a message carries from what it does to the receiver's learning or search comes from item 5, so the chosen idea applies an established control to a new mechanism. Limits: the citing papers and the five closest were read at title and abstract level, and one search engine was rate limited.

## Chosen hypothesis

Question: in agent-to-agent play, does IntentMCTS gain because the partner's path carries the partner's private wall information, or because any goal-directed path bonus densifies the reward for a 100-iteration search?

Arms. All share the memory module, 100 iterations, k = sqrt(2), gamma = 0.99, lambda = 0.9, the same start and goal pairs and the same per-episode seeds:

- A, No-Intent: `intent_mode = none`.
- B, IntentMCTS: `intent_mode = discounted`, with the path the sender computes at each switch (paper setting).
- C, Self-plan: the discounted bonus on the receiver's own `shortest_path_min_violation_with_belief` path. It uses the receiver's walls and the receiver's belief over the sender, and is recomputed at the same moments B receives a new intent. It holds the bonus and its density fixed and removes the partner's information.

Mechanism-linked predictions:

- If partner information is the reason, B takes fewer steps than C beyond the margin, and C sits nearer A. Under the same mechanism, B's advantage over C should grow with the number of intent cells that the receiver's own path does not contain.
- If shaping is the reason, B and C tie within the margin, both beat A, and B's advantage over C does not depend on that path disagreement.
- If C beats B beyond the margin, shaping explains the gain, and the partner's path is a worse guide than the receiver's own.

Primary endpoint: the ratio of geometric-mean steps, C over B, with a 95 percent interval from a bootstrap over start and goal pairs. Proposed equivalence margin: 0.95 to 1.05, the scale of the Table 1 gaps.

Secondary measures (descriptive or Holm-adjusted): switches, success within 1,000 steps, B over A and C over A ratios, revisits of intent cells, the belief Brier score at episode end, and the disagreement moderator.

Cohort: a subset of start and goal pairs on three 9 by 9 mazes, stratified by oracle episode length with weight on lengths 8 and above, where Figure 2 shows the separation. The size, seeds and discordant-pair floor are fixed in `PROTOCOL.md` from the timing preflight and a development slice. The development slice must first show B below A (the discriminating-power check).

Why an expert would care: the paper credits multi-step intent for the simulated gain. If the gain is shaping, the simulation does not support that credit at this search budget, and the user-study gains need a different explanation or their own control. If the gain is information, the paper gets the control it lacked.
