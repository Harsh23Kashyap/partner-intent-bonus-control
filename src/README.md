# src

`coordexp/` runs seeded Gnomes at Night episodes on top of the pinned mhri_intent release.

- `upstream.py` checks the checkout against `environment/upstream-inputs.json` and puts its `src/` on `sys.path`. Call `upstream.activate()` before importing the other modules.
- `episode.py` plays one episode: `run_episode(maze, arm, start, goal, seed)`. Arms: `none` (No-Intent), `discounted` (IntentMCTS), `single_step`, `self_plan` (the discounted bonus on the receiver's own belief-conditioned path) and `heuristic`. It also gives `oracle_length`.
- `cohort.py` fixes the mazes, the development split (hash bucket 0 of 10) and the per-episode seeds.
- `evaluation.py` holds the evaluation cohort rule, its seeds and the play order (`PROTOCOL.md`, Evaluation cohort).
- `analysis.py` holds the primary and secondary analysis (`PROTOCOL.md`, Analysis plan).
- `guard.py` is the start check the evaluation scripts share: a matching seal and no existing output.

`episode.py` adapts MIT-licensed code from mhri_intent; the license is in `coordexp/LICENSE-mhri_intent`.
