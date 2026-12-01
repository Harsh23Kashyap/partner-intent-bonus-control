# tests

`test_episode.py` checks that the adapted loop returns the same steps, success and switches as upstream `run_mcts` (arms none, discounted, single_step) and `run_shortest_path` under the same seed, that self_plan is deterministic, that the development split holds about a tenth of the pairs, and that the test pairs sit in it.

`test_evaluation.py` checks the evaluation cohort rule and the sealed list, the evaluation seeds, the start guard (seal and overwrite), the prefix rule and the decision table of the analysis on synthetic records. It plays no episode.

```
environment/.venv/bin/python -m pytest -q tests
```

`test_evaluation.py` imports `prt.integrity` from the research toolkit at `../../toolkit`. Without that checkout, run `environment/.venv/bin/python -m pytest -q tests/test_episode.py`.
