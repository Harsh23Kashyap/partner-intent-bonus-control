# Paper selection

Checked 30 Nov 2026. Candidates are papers from 2023 onward with Ufuk Topcu (The University of Texas at Austin) as an author. Sources: the arXiv API listing for "Ufuk Topcu" (157 entries since 1 Jan 2023), arXiv abstract pages and PDFs, GitHub repositories and Zenodo records. Each LICENSE file named below was read on the check date.

No paper was offered or named for this study, so every candidate starts equal.

## Gate used here

- Authorship: resolved from the PDF first page or arXiv metadata, by affiliation and co-authors.
- Access: open-access full text.
- Artifact: released code under a license that was read, or a mechanism small enough to rewrite. Unlicensed code stays private and is reimplemented (R2). A candidate with no code found and an unread method fails this check and is not scored.
- Data: licensed or generated.
- Compute fit: a CPU-only Apple laptop, free tools, no paid API, about 4 hours for the whole package. Speed preference for this package: a primary experiment under one CPU hour, pip- or npm-installable code, public data.
- Scale: the paper's effect should still appear at the scale this laptop can run.

Scores are given only to candidates that pass. They are judgments from abstracts, code and the paper sections read so far. Stage 3 reads the chosen paper in full. Weights: scientific value 30, centrality 25, headroom 20, scale invariance 15, application and fit 10.

## Candidates

### 1. Human-Agent Coordination in Games under Incomplete Information via Multi-Step Intent (chosen)

- Venue and year: AAMAS 2025 (proceedings line on page 1 of the arXiv v2 PDF).
- Authors: Shenghui Chen and Ruihan Zhao (equal contribution), Sandeep Chinchali, Ufuk Topcu. Topcu is 4 of 4. All four list The University of Texas at Austin, with his utexas.edu address on page 1.
- Open access: https://arxiv.org/abs/2410.18242, v2 of 17 Feb 2025, 9 pages, CC BY 4.0.
- Code: https://github.com/vivianchen98/mhri_intent, MIT ("Copyright (c) 2024 Vivian Chen"), commit 9e7c90b2a858252f2783096a54b04eb7f837923b of 13 Nov 2024, the later of the repository's two commits.
- Data: no external data. The Gnomes at Night simulator and 31 maze layout files are in the repository under its MIT license (28 numbered layouts plus `diagonals`, `human` and `quadrants`). The README does not say which three layouts the paper used (open question for stage 3). The user-study logs are not in the repository, and the human study is out of scope.
- Gate:
  - Authorship: pass.
  - Access: pass.
  - Artifact: pass. The code is pure Python. `pyproject.toml` pins gymnasium 0.29.1, matplotlib 3.9.2, hydra-core 1.3.2, tqdm 4.66.5 and websockets 13.0.1, plus unpinned numpy. Two install issues were found. The license field names `LICENSE.txt`, which the repository does not contain (its file is `LICENSE`), and whether `pip install -e .` warns or fails on that is unverified. hydra-core 1.3.2 requires antlr4-python3-runtime 4.9.*, and PyPI has only a source archive for 4.9.3, so a wheels-only install refuses it.
  - Data: pass (simulation).
  - Compute fit: pass at reduced scale only. Section 5.2 runs all 6,480 start and goal configurations (81 start cells times 80 goal cells) on each of three 9 by 9 mazes with 10 trials each, which is 194,400 episodes per method. In `scripts/mcts.py` every real step builds an MCTS with 100 iterations, and `rollout_from_state` in `mcts_intent.py` rolls out up to 100 steps per iteration. Per-episode time has not been measured.
  - Scale: pass with a condition. No learned model is involved, so a smaller cohort lowers statistical power without changing the method. The ablation gaps are small: across the four bonus schemes in Table 1, geometric-mean steps run from 44.21 to 46.31 and control switches from 17.11 to 18.09, with geometric standard deviations between 3.52 and 3.98. A scaled-down run needs every method on the same configurations and seeds so the comparison is paired. The main comparison (Figure 2) is a plot and is read at stage 3.
- Reproduction mode: R1 for the agent-to-agent simulation, run at R4 scale.
- Scores: scientific value 21, centrality 20, headroom 16, scale invariance 12, application and fit 8. Total 77 of 100.
  - Value: it tests whether a partner's multi-step intent helps a planner that holds only a belief about the walls it cannot see.
  - Centrality: last-authored, and the same four authors extended the line in IG-MCTS (candidate 2, AAMAS 2026).
  - Headroom: the testbed is modified so both players always see the goal (sections 1 and 5), and the sent intent is the sender's own shortest path given its maze and belief (`scripts/mcts.py`). The sections read so far do not test stale or wrong intent, or larger search budgets.
  - Application: a replay of one game showing both private layouts, the sent intent and the agent's belief over the partner's walls, step by step. The repository already renders belief heatmaps.

### 2. IG-MCTS: Human-in-the-Loop Cooperative Navigation under Incomplete Information

- Venue and year: AAMAS 2026, 14 pages (proceedings line on page 1). arXiv 2502.01857v2 of 9 Oct 2025, CC BY 4.0.
- Authors: Shenghui Chen, Ruihan Zhao, Sandeep Chinchali, Ufuk Topcu (4 of 4).
- Code: none found. The PDF text has no repository link, and none of the first author's 12 public GitHub repositories matches.
- Gate: fails on artifact. Not scored.
- Role here: the authors' later work in the same line. The stage 4 novelty check reads it before any extension is fixed.

### 3. Learning to Coordinate without Communication under Incomplete Information

- Venue and year: arXiv 2409.12397v3 of 31 Aug 2025. The arXiv metadata shows no venue.
- Authors: Shenghui Chen, Shufang Zhu, Giuseppe De Giacomo, Ufuk Topcu (4 of 4).
- Code: none found (no link in the PDF text, not among the first author's public repositories).
- Gate: fails on artifact. Not scored.

### 4. Human-Agent Cooperation in Games under Incomplete Information through Natural Language Communication

- Venue and year: IJCAI 2024, pages 7833 to 7841, DOI 10.24963/ijcai.2024/867 (from the repository's citation block). arXiv 2405.14173v3.
- Authors: Shenghui Chen, Daniel Fried, Ufuk Topcu (3 of 3).
- Code: https://github.com/vivianchen98/shared_control_language, CC0 1.0 (`LICENSE.txt`), head commit 483b82f4fde08a3c4d1b4a9a7ffd949f4429980e.
- Data: Gnomes at Night simulation and a human study.
- Gate: pass only with a model swap. The README says the language module needs an OpenAI API key, and paid APIs are excluded here. A local model through Ollama could replace it, but that changes the method under study, and the planner has not been tried without the language module.
- Scores: scientific value 16, centrality 15, headroom 12, scale invariance 9, application and fit 7. Total 59 of 100. Candidate 1 succeeds this paper and reuses its testbed.

### 5. Do LLMs Strategically Reveal, Conceal, and Infer Information? A Theoretical and Empirical Analysis in The Chameleon Game

- Venue and year: arXiv 2501.19398v2 of 20 Oct 2025. An earlier screen listed an AAMAS 2026 extended abstract, which the arXiv text does not mention, so the venue is unverified.
- Authors: Mustafa O. Karabag, Jan Sobotka, Ufuk Topcu (3 of 3).
- Code: https://github.com/mustafakarabag/LLMChameleon, MIT ("Copyright (c) 2025 mustafakarabag"), head commit 72da5f9d0309c8969595925e1b8a1cdc4428ef12 of 15 Oct 2025, mostly Jupyter notebooks.
- Data: categories and secret words generated by prompting an LLM, according to the earlier screen (not re-checked).
- Gate: pass at R4 with local models. The earlier screen reports Llama 3.1 70B and Qwen3 32B as the paper's open models (not re-checked). This laptop runs quantized models of about 8B through Ollama, every game costs LLM inference, and the primary run would take hours.
- Scores: scientific value 24, centrality 23, headroom 16, scale invariance 6, application and fit 8. Total 77 of 100. Scale invariance is low because the claims are about how LLMs play, and an 8B model may not play like a 70B one.

### 6. Why Do LLMs Struggle in Strategic Play? Broken Links Between Observations, Beliefs, and Actions

- Venue and year: arXiv 2605.00226v2 of 17 Sep 2026, preprint.
- Authors: Jan Sobotka, Mustafa O. Karabag, Ufuk Topcu (3 of 3).
- Code: none found (no repository link in the arXiv PDF text).
- Gate: fails on artifact. The earlier screen also reports probes of 20B to 70B models. Not scored.

### 7. Function Encoders: A Principled Approach to Transfer Learning in Hilbert Spaces

- Venue and year: ICML 2025 (arXiv comment "Final submission ICML 2025"). arXiv 2501.18373v2.
- Authors: Tyler Ingebrand, Adam J. Thorpe, Ufuk Topcu (3 of 3).
- Code: https://github.com/tyler-ingebrand/FEtransfer (head d1350280ea1a8cde1ba0c2ac22ef2b1b2e50f9c6) and https://github.com/tyler-ingebrand/FunctionEncoder (head 12ca3b5f313da71c6a2907944b9c8d38fc932780). Neither has a license: the GitHub license API returns Not Found, and `LICENSE`, `LICENSE.md`, `LICENSE.txt`, `license`, `LICENCE` and `COPYING` all return 404.
- Data: the earlier screen lists synthetic polynomials, MuJoCo Ant, CIFAR-100 and 7-Scenes, with the polynomial benchmark as the CPU-sized part (not re-checked).
- Gate: pass only as R2. The code stays private and the least-squares encoder is rewritten.
- Scores: scientific value 20, centrality 17, headroom 14, scale invariance 12, application and fit 6. Total 69 of 100.

### 8. Multi-Environment POMDPs: Discrete Model Uncertainty Under Partial Observability

- Venue and year: NeurIPS 2025 (arXiv comment "Accepted at NeurIPS 2025"). arXiv 2510.23744v1.
- Authors: Eline M. Bovy, Caleb Probine, Marnix Suilen, Ufuk Topcu, Nils Jansen (4 of 5).
- Code: https://doi.org/10.5281/zenodo.17425571, CC-BY-4.0 in the record metadata. One archive, `AB-HSVI_NeurIPS_2025.zip`, 972,483 bytes, 530 files.
- Data: models generated by scripts in the archive, per the earlier screen.
- Gate: conditional. The archive's `ReadMe.md` says "Note that running the AB-HSVI implementation requires Gurobi." Gurobi is a commercial solver. A swap to a free LP solver such as HiGHS changes the artifact, and the fit of gurobipy's size-limited license to these models is unchecked.
- Scores: scientific value 20, centrality 14, headroom 14, scale invariance 12, application and fit 6. Total 66 of 100.

### 9. Cooperative Bargaining Games Without Utilities: Mediated Solutions from Direction Oracles

- Venue and year: NeurIPS 2025, per the repository README ("Accepted at NeurIPS 2025"). arXiv 2505.14817v2.
- Authors: Kushagra Gupta, Surya Murthy, Mustafa O. Karabag, Ufuk Topcu, David Fridovich-Keil (4 of 5).
- Code: https://github.com/suryakmurthy/dibs_bargaining, head f579f27753ad8fbccc29c53d1e1464ff72d11303, no license file.
- Data: the robot-formation experiment is synthetic. The portfolio experiment downloads stock history through yfinance, and those data terms were not checked.
- Gate: pass only as R2 on robot formation, with the code kept private.
- Scores: scientific value 18, centrality 15, headroom 14, scale invariance 13, application and fit 7. Total 67 of 100.

### 10. Second-Order Algorithms for Finding Local Nash Equilibria in Zero-Sum Games

- Venue and year: arXiv 2406.03565v3 of 28 Sep 2025. The arXiv metadata shows no venue.
- Authors: Kushagra Gupta, Xinjie Liu, Ross Allen, Ufuk Topcu, David Fridovich-Keil (4 of 5).
- Code: https://github.com/CLeARoboticsLab/ZeroSumGameSolve.jl, MIT ("Copyright (c) 2023 Name of Authors anonymized for review"), head 230ab4bb15eab0084bb054e9ac57647a64af702d, Julia.
- Data: toy games generated by the code.
- Gate: pass, but setup needs a Julia install and `Pkg.instantiate()`, neither of which is pip or npm.
- Scores: scientific value 16, centrality 12, headroom 12, scale invariance 13, application and fit 5. Total 58 of 100.

### 11. Adaptive Shielding for Safe Reinforcement Learning under Hidden-Parameter Dynamics Shifts

- Venue and year: arXiv 2506.11033v2 of 30 Jan 2026. The arXiv metadata shows no venue.
- Authors: Minjae Kwon, Tyler Ingebrand, Ufuk Topcu, Lu Feng (3 of 4).
- Code: https://github.com/safe-autonomy-lab/AdaptiveShieldingFE, MIT ("Copyright (c) 2025 safe-autonomy-lab"), head e631b3f94e389c8dcd6e45fce7f961f4fc780c08. The README says it bundles OmniSafe and a copied, modified FunctionEncoder folder, and FunctionEncoder itself has no license file.
- Gate: compute fit unverified. The method trains safe RL policies through OmniSafe, and the README lines read give no run times. The license status of the copied FunctionEncoder code is also open. Not scored.

## Ranking

| Rank | Candidate | Gate | Total |
|---:|---|---|---:|
| 1 | 1. Multi-step intent (AAMAS 2025) | pass, R4 scale | 77 |
| 1 | 5. Chameleon game | pass, R4 with 8B local models | 77 |
| 3 | 7. Function encoders | R2 only | 69 |
| 4 | 9. Bargaining without utilities | R2 only | 67 |
| 5 | 8. Multi-environment POMDPs | conditional, Gurobi | 66 |
| 6 | 4. Natural-language cooperation | model swap needed | 59 |
| 7 | 10. Second-order local Nash | pass, Julia | 58 |
| none | 2, 3, 6 | no artifact found | not scored |
| none | 11 | compute unverified | not scored |

## Chosen paper and why

The winner is candidate 1, "Human-Agent Coordination in Games under Incomplete Information via Multi-Step Intent" (AAMAS 2025).

- It ties the Chameleon paper at 77, and the speed rule breaks the tie. Candidate 1 runs as pure Python on a CPU with pip-installable dependencies, MIT code and no external data. The Chameleon study needs local LLM inference for every game and loses scale invariance on an 8B model.
- Verification found two install issues and no blocker: the missing `LICENSE.txt` named in `pyproject.toml`, and the source-only antlr4 dependency of hydra-core.
- Scope: agent-to-agent simulation only. The human user study is out of scope because no participants are recruited.
- Prior work to check in stage 4: candidate 4 (the single-step predecessor) and candidate 2 (IG-MCTS, the later paper by the same four authors).

## Notes for the next stages (proposed, unrun)

- Pin the code with `git clone https://github.com/vivianchen98/mhri_intent private/mhri_intent && git -C private/mhri_intent checkout 9e7c90b2a858252f2783096a54b04eb7f837923b`.
- Stage 5 either reads the antlr4-python3-runtime 4.9.3 `setup.py` and allows that one source install, or drives `run_mcts` from its own runner without hydra.
- Time one episode before fixing the cohort size. This command is unrun and needs the stage 5 environment:

```
cd private/mhri_intent/scripts && PYTHONPATH=../src python -c "import time; from mcts import run_experiment; t = time.time(); print(run_experiment(('0000', 'discounted', (0, 0), (8, 8), 0)), round(time.time() - t, 1))"
```

- Size the cohort from that timing so the four methods fit in about one CPU hour through `python3 -m prt heavy --`, using a subset of configurations stratified by oracle episode length, with every method on the same configurations and seeds.
