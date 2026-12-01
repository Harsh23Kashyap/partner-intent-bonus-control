# Feasibility

Checked on 30 Nov 2026 on an Apple M4 Pro (14 cores, 48 GB RAM, macOS 26.7.3) with about 24 GB of free disk. Measured numbers below come from commands run here (actual local execution). The compute-fit lines are estimates and name what they assume.

## Tools

| Tool | Version | Source |
|---|---|---|
| uv | 0.11.31 | Homebrew, already installed |
| Python | 3.11.15 | Homebrew `python@3.11`, already installed |
| gymnasium | 0.29.1 | wheel, pinned by the upstream `pyproject.toml` |
| numpy | 1.26.4 | wheel; the release leaves numpy unpinned, and 1.26.4 is the last 1.x, chosen because gymnasium 0.29.1 predates numpy 2 |
| matplotlib | 3.9.2 | wheel, pinned upstream; imported by the belief module for a colour map |
| pytest | 8.3.3 | wheel, for `tests/` |

The lock resolves 20 packages, and 18 are installed (`environment/uv.lock`, sha256 `beea4e69c0f366e7fb3b983fec4400845c184ef3bbd3450a30181dd53c70edbb`). No source archive was built.

## Install commands used

From `environment/`, with the shared download cache:

```
export UV_CACHE_DIR=<workspace>/cache/uv
uv lock --python /opt/homebrew/bin/python3.11
UV_PROJECT_ENVIRONMENT=$PWD/.venv uv sync --frozen --no-build --python /opt/homebrew/bin/python3.11
```

The lock took 2.7 s and the sync 17.7 s, including about 16 s of downloads. These two commands ran directly, not through `prt heavy`, because they only download and unpack wheels.

## Pinned inputs

- Paper: arXiv 2410.18242v2, PDF sha256 `d766f25f53cf0b16694d725c5e3fcdf31955e7975deea3ea6cee8e9bedcadadf`.
- Code: mhri_intent at commit `9e7c90b2a858252f2783096a54b04eb7f837923b`, clean worktree, MIT. `environment/upstream-inputs.json` (sha256 `5af5b1c0bf04d475fb87e6ee2f68bbcb65eeb397e4d990dbd29a0e49c3f44bb8`) holds the hashes of the 13 upstream files in use: the license, `pyproject.toml`, the two scripts, the five modules on the simulation path, `envs/__init__.py` and maze layouts 0000, 0001 and 0002.
- No dataset and no model file. The mazes are JSON files in the repository.

## Isolation

- Wheels only (`no-build = true` and `--no-build`). Nothing from mhri_intent is installed. `src/coordexp/upstream.py` checks the 13 hashes, then puts the checkout's `src/` on `sys.path`.
- hydra-core is not installed, so its source-only dependency antlr4-python3-runtime 4.9.3 never arrives.
- No pickles are loaded. The trajectory dump is off (`trajectory_dump_path=None`).
- Every run starts under `/usr/bin/env -i` with `PATH=/usr/bin:/bin`, `HOME=/var/empty` and `PYTHONHASHSEED=0`, so no credential or token is in the environment. The writable paths are `results/` and `environment/.mplconfig`.
- Network is not cut at the operating-system level. The code path makes no network call (read through EOF in stage 3).

## Preflight

| Check | Command | Result |
|---|---|---|
| Upstream equivalence and cohort rules | `environment/.venv/bin/python -m pytest -q tests` through `scripts/receipt.py` | 16 passed in 3.73 s (`results/baseline/receipt-tests.json.gz`). Our loop gave the same steps, success and switches as upstream `run_mcts` for arms none, discounted and single_step on 3 development pairs, and as `run_shortest_path` on the same 3. |
| Timing | `scripts/run_dev.py --out results/baseline/preflight --arms none,discounted,single_step,self_plan,heuristic --strata 5-8,9-12 --per-stratum 1 --workers 10` | 30 episodes (6 pairs, 5 arms) in 21.4 s wall (`results/baseline/receipt-preflight.json.gz`). Per real step: 0.079 to 0.091 s for the four MCTS arms with 10 workers busy, 0.0006 s for the heuristic. Episodes ran 16 to 199 steps. |

## Compute fit

- One MCTS step costs about 0.085 s on one core, so a capped 1,000-step episode costs about 85 s and a median episode at oracle length 10 (about 66 steps in the paper) about 6 s.
- The paper's full grid is 3 mazes, 6,480 pairs, 10 trials and 4 methods: 777,600 episodes, 583,200 of them MCTS. At a guessed mean of 70 steps, the MCTS part is about 960 CPU hours, far beyond the plan's 4-hour cap. The scaled-down design (R4) stays.
- Measured in the baseline runs (12 workers): 288 MCTS episodes in run 1 used 2,519 CPU seconds (8.75 per episode) and 576 in run 2, all at oracle length 5 or more, used 6,699 (11.63 per episode, 0.102 s per step). At 11.6 s, the 4-hour cap holds about 1,240 MCTS episodes: about 410 pairs at one trial for three arms, or about 20 minutes of wall time on 12 workers.
- Stage 8 sets the size from the spread in `results/dev/`. The proposed equivalence margin of 0.95 to 1.05 needs about 1,158 pairs per comparison, which does not fit the cap.
- Disk: the virtual environment is 113 MB and the clone 78 MB. Results are text files under 10 MB.
