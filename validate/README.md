# validate

Written separately from the producer code. Nothing here imports `coordexp` or anything in `scripts/`.

| File | What it does |
|---|---|
| `validate_extension.py` | Recomputes extension run 1 from `results/extension/run-1/`, `results/eval-cohort.json` and `PROTOCOL.md`: the split and the pool, every oracle length (upstream `shortest_path_with_turns` and a separate breadth-first search), the 405-pair selection and play order, the seeds, the prefix rule, the three ratios with its own bootstrap and sign-flip code, the class, the reading and every count in `analysis-run-1.json`. It also checks the seal, the upstream pins, the receipts and the README hash table, then plants 10 corruptions and requires each one to fail. Writes `results/extension-run-1-validation.json` and refuses an existing file. |
| `compare_rerun.py` | Compares a rerun with run 1 under the protocol's rerun tolerance: episodes per (pair index, arm) as a set, `plan.json`, `failures.jsonl`, the outcome fields of `run.json` and every analysis field except timing. Writes `results/rerun.json` and refuses an existing file. |

```
environment/.venv/bin/python validate/validate_extension.py --out results/extension-run-1-validation.json
python3 validate/compare_rerun.py results/extension/run-1 results/extension/analysis-run-1.json \
  results/rerun/rerun-1 results/rerun/analysis-rerun-1.json results/rerun.json
```

`scripts/rerun_clean.sh run` runs the second command as its last step.
