"""One seeded Gnomes at Night episode per call.

The MCTS loop follows run_mcts in mhri_intent scripts/mcts.py and the heuristic follows
run_shortest_path in scripts/shortest_path_heuristic.py (both MIT, Copyright (c) 2024 Vivian Chen,
commit 9e7c90b; license in LICENSE-mhri_intent). Additions: Python random and NumPy are seeded per
episode, a self_plan arm, and counters for the single-step tie-breaker.

Call upstream.activate() before importing this module.
"""
import random
import time

import numpy as np
from mhri.algos.mcts_intent import MCTS, GameDynamics, GameState
from mhri.algos.shortest_path import shortest_path_min_violation_with_belief, shortest_path_with_turns
from mhri.algos.transition_belief import TransitionBelief
from mhri.envs.gnomes_at_night import GnomesAtNightEnv9

PATH_ACTIONS = {1: np.array([0, 1]), 2: np.array([-1, 0]), 3: np.array([0, -1]), 4: np.array([1, 0])}

# arm name -> intent_mode handed to GameDynamics
MCTS_ARMS = {"none": "none", "discounted": "discounted", "single_step": "single_step", "self_plan": "discounted"}
ARMS = tuple(MCTS_ARMS) + ("heuristic",)
STEP_CAP = 1000


def make_env(maze_id):
    return GnomesAtNightEnv9(render_mode="rgb_array", trajectory_dump_path=None, train_mazes=[maze_id],
                             communication_type="text")


def oracle_length(maze_id, start, goal):
    """Fewest moves plus control switches with both mazes known, player 0 in control first (paper, Section 5.2)."""
    env = make_env(maze_id)
    _, actions, _ = shortest_path_with_turns(PATH_ACTIONS, tuple(start), tuple(goal), env.transitions[0], env.transitions[1])
    return len(actions)


def _belief_path(env, beliefs, player_id):
    path, _, _ = shortest_path_min_violation_with_belief(
        actions=PATH_ACTIONS,
        start_state=tuple(env.token_pos.tolist()),
        final_state=tuple(env.treasure_pos.tolist()),
        transitions=env.transitions[player_id],
        teammate_transition_beliefs=beliefs[1 - player_id],
        violation_cost=10,
    )
    return path


def _mcts_episode(env, arm, start, goal):
    intent_mode = MCTS_ARMS[arm]
    env.reset(token_pos=start, treasure_pos=goal)
    states = [(i, j) for i in range(9) for j in range(9)]
    beliefs = {p: TransitionBelief(states, [0, 1, 2, 3], env.maze_shape) for p in (0, 1)}  # beliefs[i]: belief over player i's walls
    dynamics = {p: GameDynamics(player_id=p, player_transitions=env.transitions[p], teammate_transitions_belief=beliefs[1 - p],
                                teammate_intent=[], intent_mode=intent_mode) for p in (0, 1)}
    step = switches = 0
    success = terminated = truncated = False
    tie_active = tie_changed = 0
    while not (terminated or truncated) and step < STEP_CAP:
        player = env.current_player
        state = GameState(tuple(env.token_pos.tolist()), tuple(env.treasure_pos.tolist()), player)
        mcts = MCTS(initial_state=state, game_dynamics=dynamics[player], n_iterations=100,
                    exploration_constant=np.sqrt(2), gamma=0.99)
        action = mcts.search()
        if intent_mode == "single_step" and len(dynamics[player].teammate_intent) > 1:
            tie_active += 1
            # search() picks max(children, key=n_visits) unless a tied child lands on intent[1]
            default = max(mcts.root.children.values(), key=lambda c: c.n_visits).parent_action
            tie_changed += int(default != action)
        if action != 4:
            beliefs[player].update_with_trajectory([(state.token_pos, action)])
            if intent_mode == "single_step":
                dynamics[1 - player].teammate_intent = []
        else:
            if arm == "self_plan":
                # the receiver's own path: its walls and its belief over the sender, no message content
                dynamics[1 - player].teammate_intent = _belief_path(env, beliefs, 1 - player)
            elif intent_mode != "none":
                dynamics[1 - player].teammate_intent = _belief_path(env, beliefs, player)
            switches += 1
        _, reward, terminated, truncated, _ = env.step({"control": action, "comm": ""})
        success = success or reward > 0
        step += 1
    return {"steps": step, "success": bool(success), "switches": switches,
            "tie_active": tie_active, "tie_changed": tie_changed}


def _heuristic_episode(env, start, goal):
    env.reset(token_pos=start, treasure_pos=goal)
    states = [(i, j) for i in range(9) for j in range(9)]
    beliefs = {p: TransitionBelief(states, [0, 1, 2, 3], env.maze_shape) for p in (0, 1)}
    step = switches = 0
    success = terminated = truncated = False
    while not (terminated or truncated) and step < STEP_CAP:
        _, actions, _ = shortest_path_min_violation_with_belief(
            actions=PATH_ACTIONS, start_state=tuple(env.token_pos), final_state=tuple(env.treasure_pos),
            transitions=env.transitions[env.current_player], teammate_transition_beliefs=beliefs[1 - env.current_player],
            violation_cost=10)
        action = actions[0]
        if np.random.random() < 0.2:
            action = np.random.choice([1, 2, 3, 4])
        pos = (env.token_pos[0], env.token_pos[1])
        if action - 1 in env.transitions[env.current_player][pos]:
            gym_action = {"control": action - 1, "comm": ""}
            beliefs[env.current_player].update_with_trajectory([(pos, action - 1)])
        else:
            gym_action = {"control": 4, "comm": ""}
            switches += 1
        _, reward, terminated, truncated, _ = env.step(gym_action)
        success = success or reward > 0
        step += 1
    return {"steps": step, "success": bool(success), "switches": switches, "tie_active": 0, "tie_changed": 0}


def run_episode(maze_id, arm, start, goal, seed):
    """Seed both generators, build the environment, play one episode. Same seed and inputs give the same result."""
    if arm not in ARMS:
        raise ValueError(f"unknown arm {arm}")
    random.seed(seed)
    np.random.seed(seed)
    t0 = time.perf_counter()
    env = make_env(maze_id)
    start, goal = tuple(start), tuple(goal)
    out = _heuristic_episode(env, start, goal) if arm == "heuristic" else _mcts_episode(env, arm, start, goal)
    out.update({"maze": maze_id, "arm": arm, "start": list(start), "goal": list(goal), "seed": seed,
                "seconds": round(time.perf_counter() - t0, 3)})
    return out
