# scripts

| Script | What it does |
|---|---|
| `run_dev.py` | Plays the chosen arms on development pairs, stratified by oracle length. Writes `plan.json`, `episodes.jsonl` and `run.json` into a new directory and refuses an existing one. |
| `receipt.py` | Runs one command and keeps a gzip receipt (command, return code, output, timing, input hashes) through the toolkit's `run_with_receipt`. |
| `run_baseline.sh` | Stage 6 chain: tests, timing preflight, baseline run 1. |
| `run_investigate.sh` | Follow-up run 2 with more pairs for arms A and B. |
| `summarize.py` | Per-arm and per-stratum summaries, paired ratios with a pair bootstrap, and the tolerance checks from `BASELINE_FIDELITY.md`. |
| `compare_runs.py` | Checks that episodes repeated across two runs with the same seed gave identical outcomes. |
| `power_dev.py` | Discriminating-power check from development episodes: power by cohort size and the pairs an equivalence margin needs. |
| `make_eval_cohort.py` | Writes `results/eval-cohort.json` from the cohort rule in `src/coordexp/evaluation.py`. Plays no episode. |
| `run_eval.py` | Plays arms A, B and C on the sealed evaluation cohort (`PROTOCOL.md`). Refuses to start on a seal mismatch, an existing output or a cohort list the rule no longer reproduces. Writes `plan.json`, `episodes.jsonl`, `failures.jsonl` and `run.json` in exclusive mode. |
| `analyze_eval.py` | The analysis fixed in `PROTOCOL.md`, through `src/coordexp/analysis.py`. Checks the seal and refuses an existing output. |
| `run_extension.sh` | Stage 9 chain: tests, `run_eval.py`, `analyze_eval.py`, each with a receipt. |
| `rerun_clean.sh` | Stage 11 clean rerun. `env <name>` builds a fresh venv from `uv.lock` with the uv cache off. `run <name> <workers>` runs the tests, `run_eval.py` and `analyze_eval.py` from that venv into `results/rerun/` with receipts, then `validate/compare_rerun.py`. |

Run the shell scripts through `python3 -m prt heavy --` from the toolkit folder. Run the two analysis scripts with `environment/.venv/bin/python`.
