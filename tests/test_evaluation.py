"""Cohort rule, start guards, the runner on development pairs and the analysis decision table.

No evaluation-pool pair is played here.
"""
import importlib.util
import json
import os
import sys

import numpy as np
import pytest

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
from coordexp import upstream  # noqa: E402

upstream.activate()
from coordexp import analysis, cohort, episode, evaluation, guard  # noqa: E402
from prt import integrity  # noqa: E402


def _sealed_cohort():
    with open(os.path.join(PKG, "results", "eval-cohort.json")) as f:
        return json.load(f)


def test_exposed_and_development_pairs_are_outside_the_pool():
    for m, s, g in evaluation.EXPOSED:
        assert not cohort.is_dev(m, s, g)
        assert not evaluation.in_pool(m, s, g)
    s, g = cohort.dev_pairs("0001")[0]
    assert not evaluation.in_pool("0001", s, g)


def test_eval_seeds_use_their_own_prefix():
    pairs = evaluation.pool_pairs()[:200]
    seeds = [evaluation.eval_seed(*p) for p in pairs]
    assert seeds == [evaluation.eval_seed(*p) for p in pairs]
    assert all(0 <= x < 2 ** 31 - 1 for x in seeds)
    assert sum(evaluation.eval_seed(m, s, g) == cohort.dev_seed(m, s, g, 0) for m, s, g in pairs) == 0


def test_bands():
    assert [evaluation.band_of(o) for o in (4, 5, 8, 9, 12, 13, 30)] == [None, 0, 0, 1, 1, 2, 2]


def test_select_round_robin_on_synthetic_oracles():
    pool = evaluation.pool_pairs()
    fake = {p: 5 + (i % 3) * 4 for i, p in enumerate(pool)}
    order = evaluation.select(fake, per_cell=4)
    assert len(order) == 36 and [p["index"] for p in order] == list(range(36))
    for k in range(1, 5):
        cells = [(p["maze"], p["band"]) for p in order[:9 * k]]
        assert all(cells.count(c) == k for c in set(cells)) and len(set(cells)) == 9
    assert order == evaluation.select(fake, per_cell=4)
    with pytest.raises(ValueError):
        evaluation.select({p: 5 for p in pool[:10]}, per_cell=4)


def test_sealed_cohort_follows_the_rule():
    order = _sealed_cohort()["order"]
    assert len(order) == 9 * evaluation.PER_CELL
    for p in order:
        assert evaluation.in_pool(p["maze"], p["start"], p["goal"])
        assert p["seed"] == evaluation.eval_seed(p["maze"], p["start"], p["goal"])
        assert episode.oracle_length(p["maze"], p["start"], p["goal"]) == p["oracle"]
        assert evaluation.band_of(p["oracle"]) == p["band"]
    for k in (1, 33, 45):
        cells = [(p["maze"], p["band"]) for p in order[:9 * k]]
        assert all(cells.count(c) == k for c in set(cells))


def test_preflight_refuses_a_changed_file_a_missing_seal_and_an_existing_output(tmp_path):
    pkg = str(tmp_path)
    (tmp_path / "code.py").write_text("x = 1\n")
    assert guard.preflight(pkg, ["results/out"]) == ["no seal at results/freeze.json"]
    integrity.seal(pkg, ["code.py"])
    assert guard.preflight(pkg, ["results/out"]) == []
    (tmp_path / "results" / "out").mkdir()
    assert guard.preflight(pkg, ["results/out"]) == ["results/out exists; results are never overwritten"]
    (tmp_path / "code.py").write_text("x = 2\n")
    assert "changed: code.py" in guard.preflight(pkg, [])
    with pytest.raises(FileExistsError):
        integrity.seal(pkg, ["code.py"])


def test_runner_and_analysis_call_the_guard():
    for name in ("run_eval.py", "analyze_eval.py"):
        with open(os.path.join(PKG, "scripts", name)) as f:
            text = f.read()
        assert "guard.preflight(PKG" in text and "open_new" in text


def _order(n):
    return [{"index": i, "maze": analysis.MAZES[i % 3], "band": (i // 3) % 3, "start": [i % 9, (i // 9) % 9],
             "goal": [8 - i % 9, 0]} for i in range(n)]


def _episodes(order, steps_by_arm, rng):
    out = []
    for p in order:
        base = float(rng.integers(20, 200))
        noise = rng.normal(0, 0.3, size=3)
        for k, arm in enumerate(analysis.ARMS):
            steps = max(5, int(round(base * steps_by_arm[arm] * np.exp(noise[k]))))
            out.append({"index": p["index"], "arm": arm, "steps": steps, "success": True, "switches": 3, "seconds": 1.0})
    return out


def test_complete_prefix_stops_at_the_first_incomplete_pair_and_skips_failed_ones():
    order = _order(6)
    eps = _episodes(order, {"none": 1, "discounted": 1, "self_plan": 1}, np.random.default_rng(0))
    eps = [r for r in eps if not (r["index"] == 4 and r["arm"] == "self_plan")]
    kept, skipped = analysis.complete_prefix(order, analysis.index_episodes(eps), failed=frozenset({1}))
    assert kept == [0, 2, 3] and skipped == [1]


@pytest.mark.parametrize("ci95,ci90,n,disc,expected", [
    ([1.05, 1.30], [1.07, 1.27], 405, 400, "B fewer steps"),
    ([0.70, 0.88], [0.72, 0.86], 405, 400, "C fewer steps"),
    ([0.93, 1.08], [0.94, 1.07], 405, 400, "tie"),
    ([1.01, 1.10], [1.02, 1.09], 405, 400, "tie"),
    ([0.88, 1.12], [0.90, 1.10], 405, 400, "tie"),
    ([0.85, 1.20], [0.88, 1.17], 405, 400, "inconclusive: interval too wide"),
    ([1.05, 1.30], [1.07, 1.27], 299, 299, "inconclusive: fewer than the minimum pairs"),
    ([1.05, 1.30], [1.07, 1.27], 405, 199, "inconclusive: fewer than the minimum discordant pairs"),
])
def test_decision_table(ci95, ci90, n, disc, expected):
    assert analysis.classify(ci95, ci90, n, disc) == expected


def test_holm_is_monotone_and_capped():
    assert analysis.holm({"a": 0.01, "b": 0.04}) == {"a": 0.02, "b": 0.04}
    assert analysis.holm({"a": 0.6, "b": 0.7}) == {"a": 1.0, "b": 1.0}


@pytest.mark.parametrize("c_factor,expected_reading", [(1.30, "information"), (0.85, "shaping")])
def test_analyze_on_synthetic_runs(c_factor, expected_reading):
    order = _order(405)
    rng = np.random.default_rng(1)
    eps = _episodes(order, {"none": 1.0, "discounted": 0.85, "self_plan": 0.85 * c_factor if c_factor > 1 else 0.85}, rng)
    out = analysis.analyze(order, eps, [])
    assert out["pairs_analysed"] == 405
    assert out["reading"] == expected_reading
    assert out["primary"]["discordant_pairs"] >= analysis.MIN_DISCORDANT


def test_analyze_is_deterministic_and_short_runs_are_inconclusive():
    order = _order(120)
    eps = _episodes(order, {"none": 1.0, "discounted": 0.85, "self_plan": 1.2}, np.random.default_rng(2))
    a, b = analysis.analyze(order, eps, []), analysis.analyze(order, eps, [])
    assert a == b
    assert a["primary_class"] == "inconclusive: fewer than the minimum pairs" and a["reading"] == "inconclusive"


def test_many_failed_pairs_make_the_result_inconclusive():
    order = _order(405)
    eps = _episodes(order, {"none": 1.0, "discounted": 0.85, "self_plan": 1.1}, np.random.default_rng(3))
    failures = [{"index": i} for i in range(9)]
    out = analysis.analyze(order, [r for r in eps if r["index"] >= 9], failures)
    assert out["pairs_failed_skipped"] == list(range(9))
    assert out["primary_class"] == "inconclusive: more than 2 percent of pairs failed"


def _load_script(name):
    scripts = os.path.join(PKG, "scripts")
    if scripts not in sys.path:
        sys.path.insert(0, scripts)  # spawned workers import the script module by name
    spec = importlib.util.spec_from_file_location(name, os.path.join(scripts, f"{name}.py"))
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def test_runner_and_analysis_end_to_end_on_development_pairs(tmp_path, monkeypatch):
    run_eval, analyze_eval = _load_script("run_eval"), _load_script("analyze_eval")
    dev = [("0000", (0, 3), (0, 5)), ("0001", (0, 3), (1, 3))]
    assert all(cohort.is_dev(*p) for p in dev)
    order = [{"index": i, "maze": m, "start": list(s), "goal": list(g), "band": 0, "oracle": 2, "seed": 99 + i}
             for i, (m, s, g) in enumerate(dev)]
    (tmp_path / "results").mkdir()
    (tmp_path / "results" / "eval-cohort.json").write_text(json.dumps({"order": order}))
    integrity.seal(str(tmp_path), ["results/eval-cohort.json"])
    monkeypatch.setattr(run_eval, "PKG", str(tmp_path))
    monkeypatch.setattr(analyze_eval, "PKG", str(tmp_path))
    monkeypatch.setattr(run_eval.evaluation, "pool_pairs", lambda: dev)
    monkeypatch.setattr(run_eval.evaluation, "select", lambda oracle_of: order)
    monkeypatch.setattr(sys, "argv", ["run_eval.py", "--out", "results/run", "--workers", "2"])
    run_eval.main()
    run_dir = tmp_path / "results" / "run"
    episodes = [json.loads(line) for line in (run_dir / "episodes.jsonl").read_text().splitlines()]
    assert sorted((r["index"], r["arm"]) for r in episodes) == sorted((i, a) for i in (0, 1) for a in evaluation.ARMS)
    assert all(r["seed"] == order[r["index"]]["seed"] for r in episodes)
    run = json.loads((run_dir / "run.json").read_text())
    assert (run["episodes"], run["failures"], run["stopped_by"]) == (6, 0, None)
    with pytest.raises(SystemExit):
        run_eval.main()
    analyze_eval.main("results/run", "results/analysis.json")
    result = json.loads((tmp_path / "results" / "analysis.json").read_text())
    assert result["pairs_analysed"] == 2 and result["reading"] == "inconclusive"
    with pytest.raises(SystemExit):
        analyze_eval.main("results/run", "results/analysis.json")


def test_play_records_a_failure_after_one_retry():
    run_eval = _load_script("run_eval")
    rec, fail = run_eval._play((7, "0000", "no_such_arm", [0, 3], [0, 5], 1))
    assert rec is None and fail["index"] == 7 and "unknown arm" in fail["error"]
