# A same-bonus control for IntentMCTS in Gnomes at Night

Live site: https://harsh23kashyap.github.io/partner-intent-bonus-control/

An independent study of "Human-Agent Coordination in Games under Incomplete Information via Multi-Step Intent" by Shenghui Chen, Ruihan Zhao, Sandeep Chinchali and Ufuk Topcu (AAMAS 2025, arXiv 2410.18242v2), run in simulation on the authors' released planner (mhri_intent, commit `9e7c90b`). It adds one control arm the paper does not have, runs it beside the paper's IntentMCTS and No-Intent arms on a sealed cohort, and ships a static site for inspecting every pair.

## Question

Does IntentMCTS take fewer steps than No-Intent because of the partner's private wall information in its intent, or because any goal-directed path bonus helps a 100-iteration search?

The control keeps IntentMCTS's bonus, its strength and its recompute times, and swaps the partner's path for the receiver's own belief-conditioned path to the goal.

## Finding

In simulation, on 405 of 17,519 evaluation-pool pairs, 1 trial each, on three 9 by 9 mazes that may not be the paper's, the control took 0.931 times IntentMCTS's steps (95 percent interval 0.848 to 1.024). The 405 pairs have oracle length 5 or more, with 45 pairs per maze and length band, picked by hash (`PROTOCOL.md`, Evaluation cohort).

The 95 percent interval includes 1.00 and the 90 percent interval, 0.861 to 1.009, reaches below the tie margin of 0.90 to 1.11, so under the sealed decision table the result is inconclusive: it shows neither that the partner's information helps nor that the two arms tie.

The control's result beside it: both bonus arms took fewer steps than No-Intent, IntentMCTS 0.877 times its steps (95 percent interval 0.794 to 0.969) and the control 0.816 times (0.743 to 0.900), each with a Holm-adjusted p below 0.05.

Full numbers, breakdowns and what failed: `FINDINGS.md`. Every claim with its evidence pointer: `CLAIMS.md` and `claims.json`.

## Reproduced, extended, built

- Reproduced (before the seal, development pairs only): on 288 development pairs kept out of the evaluation pool, IntentMCTS took 0.867 times No-Intent's steps (95 percent interval 0.772 to 0.973), the direction the paper reports. In the paper's Single-Step-Intent arm, the tie-breaker changed the chosen move 0 times in 10,379 steps that had an intent of two or more cells, on 96 development pairs. Details: `BASELINE_FIDELITY.md`.
- Extended and measured: arm C, the own-path control, against IntentMCTS (B) and No-Intent (A) on the same pairs and seeds. The protocol, cohort, analysis and code were sealed in `results/freeze.json` before any evaluation episode ran. A separately written validator recomputed the result (59 of 59 checks, 10 of 10 planted corruptions rejected) and a clean rerun from a fresh environment replayed all 1,215 episodes with identical outcomes.
- Built: a case inspector (`website/`). Pick any of the 405 pairs by maze, length band or search, see the maze from either player's side, compare the three arms' steps and switches, and download a case packet that `tools/check_export.py` checks against the raw episodes. The site replays saved outputs only; nothing on it is computed live.

## Run it

Python 3.11 and uv 0.11 or later. From this folder:

```sh
git clone https://github.com/vivianchen98/mhri_intent private/src-clone/mhri_intent
git -C private/src-clone/mhri_intent checkout 9e7c90b2a858252f2783096a54b04eb7f837923b
(cd environment && uv sync --frozen --no-build --python 3.11)
environment/.venv/bin/python -m pytest -q tests/test_episode.py
```

`tests/test_evaluation.py`, the seal check in `src/coordexp/guard.py` and the receipt wrapper in `scripts/receipt.py` import a small `prt` helper module from the research toolkit, which this release does not include. Without it, run `tests/test_episode.py` and the rerun comparison below, which need only the environment.

Validators, writing into a new folder (each refuses an existing output file):

```sh
mkdir -p checks
environment/.venv/bin/python validate/validate_extension.py --out checks/extension-run-1-validation.json
python3 validate/compare_rerun.py results/extension/run-1 results/extension/analysis-run-1.json \
  results/rerun/rerun-1 results/rerun/analysis-rerun-1.json checks/rerun.json
```

On the full package the first printed `checks 59/59 ok; corruptions rejected 10/10 (without hash checks 10); passed=True` (record: `results/extension-run-1-validation.json`). It cannot repeat that on this public copy: it reads the run receipts and `results/extension/README.md`, which are withheld here, and it checks `PROTOCOL.md` against the seal. The second needs no withheld file and printed `rerun matched=True: 99 field groups compared, 0 differences` on this copy.

Withheld from this copy because they record local file paths: the 11 run receipts (`*.json.gz`), `results/rerun.json`, `results/extension/README.md`, `results/rerun/README.md` and `qa/export-check.log`. `PROTOCOL.md` and `FEASIBILITY.md` are published with those paths replaced, so this `PROTOCOL.md` no longer matches its sha256 in `results/freeze.json`, which seals the unedited original.

The evaluation run (`scripts/run_extension.sh`) took 1,122.5 s of wall time on 12 workers and the clean rerun (`scripts/rerun_clean.sh`) 1,432.4 s on 10 workers. Usage is in `scripts/README.md`, and both refuse to write over an existing run.

Site:

```sh
cd website
npm ci
npm run build      # checks saved public data, type-checks, builds dist/
npm run check      # checks the projection, claims, numbers and local links
npm run check:full  # also compares maze output with the pinned upstream checkout
npm run preview    # serves dist/ on 127.0.0.1
```

`SITE_BASE` sets the base path. The repository build uses `/partner-intent-bonus-control/` for GitHub Pages. `website/README.md` describes the checks and the saved-data boundary.

The browser and layout results are in `qa/qa-report.json` and `qa/layout-check-summary.json`. A case packet downloaded by the inspector passes `python3 tools/check_export.py <case packet>`. The layout run covers chart labels, table columns, word wrapping, card boundaries and the skip link at phone and tablet sizes, including 200 and 250 percent text. It needs Playwright and Google Chrome (`tools/README.md`). The fresh hosted review from 31 December 2026 is in `website/UI-REVIEW.md` and `qa/refresh-2026-12-31.json`.

## Evidence labels

Each claim in `claims.json` carries one label: `locally frozen` (fixed in the sealed protocol before the run), `actual local execution` (run here, not part of the rerun comparison), `authored diagnostic` (a counter we added), `separately implemented local validation` (recomputed by the validator), `clean rerun` (replayed identically from a fresh environment), `unrun`. The public site is live at the link above. `qa/qa-report.json` records the latest local browser checks. The current live release is verified separately after publication.

## Limits

- This is self-play in simulation with the released planner at 100 MCTS iterations per step, 1 trial per pair against the paper's 10; it says nothing about the paper's user study.
- All three arms keep the paper's memory module, which learns about the partner's walls from its observed moves, so the comparison measures what the intent message adds beyond that belief.
- At 405 pairs a true tie would show as a tie with probability about 0.34, so an inconclusive result was the more likely outcome if the two arms were equal.
- The three mazes (0000, 0001, 0002) were fixed before any run; the paper does not name its simulation mazes. The ratio ranges from 0.846 to 1.052 across them, reported and not modelled.
- Not run: more than 1 trial per pair, other 9 by 9 mazes, other search budgets, and the per-switch measures the sealed code does not log.
- The validator imports none of the study code, but its author had read the headline ratios before writing it. That makes it a separate implementation, not an independent analysis.

## Licenses and credits

- Our code and result files: MIT (`LICENSE`).
- mhri_intent (MIT, Copyright (c) 2024 Vivian Chen): the planner the study runs, adapted in `src/coordexp/episode.py` (license in `src/coordexp/LICENSE-mhri_intent`), and the three maze layouts copied into `website/public/data.json`.
- Fonts (SIL Open Font License 1.1), icons (Lucide, ISC, and Feather, MIT) and design guidance (Unslop, CC BY 4.0): `THIRD_PARTY_NOTICES.md`. Data, dependencies and what is not redistributed: `DATA_AND_LICENSES.md`.

Built by Harsh Kashyap.

An independent study of "Human-Agent Coordination in Games under Incomplete Information via Multi-Step Intent"; not affiliated with or endorsed by its authors.
