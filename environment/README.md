# Environment

Everything the baseline needs, pinned. Setup took 18 seconds here, most of it downloads.

## Pieces

- `pyproject.toml` and `uv.lock`: Python 3.11, gymnasium 0.29.1, numpy 1.26.4, matplotlib 3.9.2 and pytest 8.3.3, plus their dependencies (18 installed packages). `no-build = true`, so uv installs wheels only and runs no setup script.
- `upstream-inputs.json`: the mhri_intent commit and the sha256 of the 13 upstream files the runner imports or the tests compare against. `src/coordexp/upstream.py` refuses to start if any of them differ.
- `.venv/` and `.mplconfig/` are local and never shipped.

hydra-core, tqdm and websockets from the upstream `pyproject.toml` are not installed. Our runner calls the planner directly. The tests stub hydra, omegaconf and tqdm only to import the upstream scripts for comparison. This avoids antlr4-python3-runtime 4.9.3, which PyPI ships only as a source archive.

## Fresh machine

From the package root, with uv 0.11 or later and a Python 3.11 interpreter:

```
git clone https://github.com/vivianchen98/mhri_intent private/src-clone/mhri_intent
git -C private/src-clone/mhri_intent checkout 9e7c90b2a858252f2783096a54b04eb7f837923b
cd environment
uv sync --frozen --no-build --python 3.11
cd ..
environment/.venv/bin/python -m pytest -q tests
```

`MHRI_CHECKOUT=<path>` points the runner at a checkout somewhere else. The hash check still applies.

## Running experiments

Runs go through the toolkit lock with a cleared environment, so no credential reaches the planner:

```
cd ../../toolkit && python3 -m prt heavy -- /bin/bash <package>/scripts/run_baseline.sh
```

`scripts/run_baseline.sh` starts each step under `/usr/bin/env -i` with `HOME=/var/empty`, `PYTHONHASHSEED=0` and `MPLCONFIGDIR` set to `environment/.mplconfig`. The planner makes no network calls (read in the source, not enforced by the operating system).
