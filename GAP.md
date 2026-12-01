# Gap analysis

Paper: Chen, Zhao, Chinchali, Topcu, "Human-Agent Coordination in Games under Incomplete Information via Multi-Step Intent", AAMAS 2025, arXiv 2410.18242v2. Code: `mhri_intent` at commit `9e7c90b`. Read on 30 Nov 2026; nothing below has been run except the one formula check labelled as an authored diagnostic.

## Demonstrated

What the paper shows, on what data, under what assumptions.

- Game (Definition 1, page 2). Two players move one token through a maze. Each knows only its own walls (its own deterministic transition function), may take several moves per turn, and may pass control at a cost of 1 step. In the testbed both players see the goal from the start (Section 5). Reward is 100 at the goal and -1 per step.
- Memory module (Section 4.1, Algorithm 1, Theorem 1). Each partner transition gets a Beta belief, updated from the partner's observed moves: the move taken adds c+ to alpha, every other in-bounds move from that cell adds c- to beta, with c+ > c-. Eq. (5) ties c+ to c- and theta so the weighted likelihood sums to 1.
- Planner (Section 4.2, Algorithm 2). IntentMCTS is UCT with 100 iterations, k = sqrt(2), gamma = 0.99 and random rollouts of up to 100 steps. Nodes where the partner is in control expand every action, with feasibility taken from the belief, and eq. (9) mixes the child return with the parent's current mean by that feasibility. The partner's intent enters only as a bonus on the agent's own moves: lambda^(m-i) for landing on the i-th of m intent cells (eq. 11), never more than the step cost.
- Intent in simulation (Section 5.1). At every control switch the sender sends its belief-conditioned shortest path to the goal: its own walls are exact, and a crossing of one of its walls costs 10(1 - delta), where delta is its belief that the partner can make that move.
- Main simulation result (Figure 2, page 6). Three 9 by 9 mazes, all 6,480 start and goal pairs, 10 trials each, four methods. My reading of the rendered source figure (approximate values):
  - IntentMCTS (orange) and No-Intent (yellow) have equal medians up to oracle length 4. From length 5 they separate. At length 10 the medians are about 10^1.82 and 10^1.91 steps, so No-Intent takes about 1.2 times as many.
  - Single-Step-Intent (blue) and No-Intent boxes look the same at every oracle length, for steps and for switches.
  - The heuristic (gray) has a lower median than all three MCTS methods at every oracle length from 4 to 18. At length 10 its median is about 10^1.28, near 19 steps. Its upper tail reaches the 1,000-step cap. Success is 88 percent for the heuristic and over 99 percent for the MCTS methods (text, page 6).
- Ablation (Table 1, page 7). Across all trials, the discounted bonus gives 44.21 geometric-mean steps. The fixed, first-step-only and length-inverse bonuses take 3.3, 4.7 and 4.0 percent more steps, and 2.0, 5.4 and 5.7 percent more switches (17.11 against 17.45, 18.03 and 18.09). Geometric SDs are 3.92 to 3.98 for steps. No interval or test is given.
- User study (Section 6). 18 participants each played the heuristic, single-step and multi-step agents on one maze ("human" in `server/config/server.yaml`), three configurations each. Success was 38.89, 51.85 and 57.41 percent. Those are 21, 28 and 31 of 54 games by my arithmetic, so "18.52%" and "5.56%" are percentage points. No statistical test is reported. This part is out of scope here.
- Assumptions: deterministic walls; the goal is known to both; in simulation the partner is the same planner with the same intent model (self-play); the intent is truthful, fresh at every switch and delivered without loss; moves are observed exactly.

## Reproducible here

- Mode R1 at R4 scale: the released MIT code, run fresh on its own maze files, on a stated subset. It is pure Python (gymnasium, numpy, matplotlib, hydra, tqdm), CPU only, with no learned model and no external data.
- Arms the code supports through `intent_mode`:
  - `discounted` (IntentMCTS), `none` (No-Intent), `single_step` (the tie-breaker), `fixed` and `length_inverse`.
  - `scripts/shortest_path_heuristic.py` is the heuristic baseline.
  - The first-step-only arm needs one change: `scripts/mcts.py` line 125 rejects its mode name `single_step_reward`.
- Scale: the paper ran 194,400 episodes per method. Here, a subset of start and goal pairs stratified by oracle episode length, every arm on the same pairs and the same seeds. The release sets no seed anywhere, so a runner has to seed Python `random` and NumPy per episode. Per-episode time is unmeasured (preflight unrun; the command is in `SELECTION.md`).
- Mazes: the paper does not name its three. Twenty-one layouts are 9 by 9 (0000 to 0017, diagonals, human, quadrants). The ten 12 by 12 layouts do not fit `GnomesAtNightEnv9`, which hardcodes 9 by 8 and 8 by 9 wall arrays (`gnomes_at_night.py` lines 463 to 464; read, not run). The protocol picks 0000, the config default, plus two more numbered layouts by a rule fixed before any run.
- Baseline target: the qualitative ordering of Figure 2, not its exact values, because the mazes and seeds are unknown. IntentMCTS should take fewer steps and switches than No-Intent from oracle length 5 upward, Single-Step should match No-Intent, and the heuristic should have the lower median but the lower success rate.
- Install: hydra-core 1.3.2 needs antlr4-python3-runtime 4.9.3, which PyPI ships only as source. A runner can call `run_mcts` directly and skip hydra.
- Not reproducible here: the user study (no participants; logs not released), so Figures 3 and 4 stay as reported.

## Weakness

1. The intent effect is not separated from reward densification. IntentMCTS adds a bonus of up to 1 per own move on cells of a path the partner computed from its private maze. No-Intent removes the bonus and the partner's information together, and every Table 1 arm keeps the partner's path. The planner has 100 iterations and uniformly random rollouts of up to 100 steps (`mcts_intent.py` lines 120 to 136) with one reward of 100 at the goal. In that setting any goal-directed path bonus could help, whoever computed the path. Section 1 says the bonus "helps densify the typically sparse reward structure", but no experiment isolates that role. The claim that partner intent improves coordination needs an arm with the same bonus and no partner information.
2. The single-step baseline is close to a no-op as implemented. The tie-breaker acts only when two root children have exactly the same visit count and one of them lands on `intent[1]` (`mcts_intent.py` lines 197 to 207), and Figure 2 shows Single-Step and No-Intent alike at every oracle length. The single-step comparison mostly measures No-Intent.
3. Against the heuristic, the simulation shows a trade-off. The heuristic has the lower median steps from oracle length 4 to 18 but fails 12 percent of trials. The conclusion's "outperforms baseline methods in terms of steps, turns, and success rates" holds against the MCTS baselines and on success, not on median steps against the heuristic.
4. The code's belief update differs from eq. (5). It uses c+ = 3 (`transition_belief.py` line 99) and computes c- as log(1 - (1 - theta)^3) / log(theta) (lines 32 to 36 and 109), which is eq. (5) with c+ and c- exchanged. Authored diagnostic (formula check, actual local execution):

   | theta | code c- | eq. (5) c- (with c+ = 3) | theta^3 + (1 - theta)^(code c-) |
   |---|---|---|---|
   | 0.2 | 0.4458 | 0.0360 | 0.9133 |
   | 0.5 | 0.1926 | 0.1926 | 1.0000 |
   | 0.8 | 0.0360 | 0.4458 | 1.4557 |

   In the code, a "no move here" observation counts more once the belief already leans towards a wall. Eq. (5) does the reverse. Separately, constant c+ and c- with c+ > c- cannot satisfy eq. (5) for every theta, so the update is a tempered heuristic, not the exact posterior that Theorem 1 suggests. The effect on play is unmeasured.
5. The bonus is never used up. Every landing on any intent cell pays again (`mcts_intent.py` lines 61 to 71). At the last intent cell the discounted bonus is 0.9^0 = 1, which cancels the step cost, so a rollout loses nothing by circling the end of the intent. Whether real play loiters there is unmeasured.
6. Weak statistics. No seed is set (the seed lines in `gnomes_at_night.py` lines 195 to 206 are commented out), so arms do not share random streams. Table 1's gaps of 2.0 to 5.7 percent have no interval against geometric SDs near 3.9. Figure 2 pools three mazes.
7. Self-play only. The simulated partner is the same planner with the same intent rule, so the intent is always truthful, fresh, and built the way the receiver would build it. Stale, wrong or differently generated intent is not tested. The conclusion lists a data-driven intent model as future work.
8. Smaller code points, read and not run:
   - In rollouts, a switch move is scored by `get_reward` for the new controller and can pay the bonus (`mcts_intent.py` line 130), while expansion scores a switch as a flat -1 (lines 78 to 86).
   - The intent search relaxes a cell when either its step count or its violation count improves (`shortest_path.py` lines 412 to 414), so it may not return the minimum of steps plus 10 times expected violations.
   - The intent search shuffles move order with the unseeded NumPy generator (line 391), so the intent itself is random.

## Prior work

Does the paper or later work already test the idea?

- The paper's own arms: No-Intent drops the bonus and the information together, and the Table 1 schemes change the bonus shape but keep the partner's path. No arm keeps the bonus and drops the partner's information.
- The predecessor (Chen, Fried, Topcu, IJCAI 2024, arXiv 2405.14173) uses single-step flags as a tie-breaker inside information-set MCTS. It does not test the bonus.
- Chen, Zhu, De Giacomo, Topcu (arXiv 2409.12397) coordinate without messages by reading the partner's action sequences as intent, and report results close to direct communication. That is evidence that observed moves already carry much of the information, but it uses a different method (transducers built from automata) and no reward bonus.
- IG-MCTS (arXiv 2502.01857), the same four authors' later work, moves to a robot that shares camera views with a human and plans for information gain. It does not revisit the reward bonus.
- GenCoord (arXiv 2608.22055) cites the paper and studies LLM agents that exchange executable commitments. It includes a control that separates message structure from message length, but has no planner shaping arm.
- Lowe et al. (AAMAS 2019, arXiv 1903.05168) show that communication can look useful while the messages do not affect the partner, and recommend causal ablations. The chosen idea applies that kind of control to IntentMCTS.
- Ng, Harada and Russell (ICML 1999, the paper's reference [22]) show that potential-based shaping keeps optimal policies. The intent bonus is not potential-based, so it can change what the planner prefers.
- None of the 7 citing records found (listed in `IDEAS.md`) reports a same-bonus, no-information control. That conclusion rests on titles and abstracts, not full texts.

## Outcomes

Arms on the same start and goal pairs and the same seeds: A, No-Intent; B, IntentMCTS with the partner's intent (paper setting); C, the same discounted bonus on the receiver's own belief-conditioned shortest path, recomputed whenever control arrives. C carries no partner information beyond what the receiver already holds. Primary endpoint: the ratio of geometric-mean steps, C over B, with a 95 percent interval from a bootstrap over start and goal pairs. The margin is proposed here and fixed in `PROTOCOL.md` after the timing preflight.

- Useful:
  - B takes fewer steps than C, outside the margin, and C sits nearer A: the partner's private information is what the bonus carries.
  - B and C are equivalent and both beat A: the simulated gain is shaping for a budget-limited planner, and the paper's attribution to partner intent does not hold at this budget.
  - C beats B outside the margin: shaping explains the gain, and the partner's path is a worse guide than the receiver's own.
  Each of these is useful, because the paper's arms cannot tell them apart.
- Tie: the 90 percent interval for the C over B ratio lies inside 0.95 to 1.05. That counts as equivalence and supports the shaping reading. If A, B and C all tie, the paper's ordering did not appear at this scale, and the mechanism question is inconclusive.
- Failure: the development slice does not show B below A (the discriminating-power check), so the design changes (more pairs, harder strata or other mazes) before the seal; or the interval is too wide to show either superiority or equivalence, which is reported as inconclusive and never as favourable; or the runs do not fit the budget, so the package becomes an execution kit with the exact commands.
