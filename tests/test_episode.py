"""The adapted loop must match upstream run_mcts and run_shortest_path episode for episode under the same seed."""
import os
import random
import sys
import types

import numpy as np
import pytest

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
from coordexp import upstream  # noqa: E402

CHECKOUT = upstream.activate()
from coordexp import cohort, episode  # noqa: E402


def _upstream_scripts():
    """Import scripts/mcts.py and scripts/shortest_path_heuristic.py with hydra, omegaconf and tqdm stubbed out."""
    for name in ("hydra", "omegaconf", "tqdm"):
        stub = types.ModuleType(name)
        stub.main = lambda **kw: (lambda f: f)
        stub.DictConfig = dict
        sys.modules.setdefault(name, stub)
    sys.path.insert(0, os.path.join(CHECKOUT, "scripts"))
    import mcts
    import shortest_path_heuristic
    return mcts, shortest_path_heuristic


# development-slice pairs with oracle length 2, so no evaluation-pool pair is played
CASES = [("0000", (0, 3), (0, 5)), ("0001", (0, 3), (1, 3)), ("0002", (0, 1), (1, 0))]


@pytest.mark.parametrize("maze,start,goal", CASES)
@pytest.mark.parametrize("arm", ["none", "discounted", "single_step"])
def test_matches_upstream_mcts(maze, start, goal, arm):
    mcts, _ = _upstream_scripts()
    seed = 12345
    random.seed(seed)
    np.random.seed(seed)
    ref_env = episode.make_env(maze)
    ref = mcts.run_mcts(ref_env, arm, start, goal)
    ours = episode.run_episode(maze, arm, start, goal, seed)
    assert (ours["steps"], ours["success"], ours["switches"]) == ref


@pytest.mark.parametrize("maze,start,goal", CASES)
def test_matches_upstream_heuristic(maze, start, goal):
    _, heur = _upstream_scripts()
    seed = 777
    random.seed(seed)
    np.random.seed(seed)
    ref = heur.run_shortest_path(episode.make_env(maze), start, goal)
    ours = episode.run_episode(maze, "heuristic", start, goal, seed)
    assert (ours["steps"], ours["success"], ours["switches"]) == ref


def test_self_plan_is_deterministic():
    a = episode.run_episode("0000", "self_plan", (0, 3), (1, 2), 99)
    b = episode.run_episode("0000", "self_plan", (0, 3), (1, 2), 99)
    assert {k: v for k, v in a.items() if k != "seconds"} == {k: v for k, v in b.items() if k != "seconds"}


def test_dev_split_is_about_one_tenth_and_disjoint():
    for maze in cohort.MAZES:
        dev = cohort.dev_pairs(maze)
        assert 550 < len(dev) < 750
        assert all(cohort.is_dev(maze, s, g) for s, g in dev)
        assert len(cohort.all_pairs(maze)) == 6480


def test_cases_are_development_pairs():
    assert all(cohort.is_dev(m, s, g) for m, s, g in CASES + [("0000", (0, 3), (1, 2))])


def test_oracle_length_counts_moves_and_switches():
    assert episode.oracle_length("0000", (4, 4), (4, 4)) == 0
    assert episode.oracle_length("0000", (0, 5), (0, 4)) == 1
