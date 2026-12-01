"""Evaluation cohort rule, fixed at the protocol seal (PROTOCOL.md, Evaluation cohort).

Pool: ordered start and goal pairs on mazes 0000 to 0002 outside the development bucket, minus the
four pairs in results/exposure-ledger.md. Eligible: oracle length 5 or more, in bands 5 to 8, 9 to 12
and 13 or more. Each maze and band cell keeps the PER_CELL pairs with the smallest eval-pick hash.
The play order is round robin over the nine cells by rank, so the first 9k pairs hold k per cell.
"""
import hashlib

from . import cohort

BANDS = ((5, 8), (9, 12), (13, None))
PER_CELL = 45
ARMS = ("none", "discounted", "self_plan")  # A, B, C
EXPOSED = frozenset({("0000", (0, 0), (0, 2)), ("0000", (0, 0), (0, 3)),
                     ("0001", (4, 4), (4, 6)), ("0002", (8, 8), (7, 8))})


def band_of(oracle):
    for i, (lo, hi) in enumerate(BANDS):
        if oracle >= lo and (hi is None or oracle <= hi):
            return i
    return None


def in_pool(maze, start, goal):
    start, goal = tuple(start), tuple(goal)
    return not cohort.is_dev(maze, start, goal) and (maze, start, goal) not in EXPOSED


def pool_pairs():
    return [(m, s, g) for m in cohort.MAZES for s, g in cohort.all_pairs(m) if in_pool(m, s, g)]


def pick_key(maze, start, goal):
    return hashlib.sha256(f"eval-pick|{maze}|{start[0]},{start[1]}|{goal[0]},{goal[1]}".encode()).hexdigest()


def eval_seed(maze, start, goal, trial=0):
    return cohort._h(f"eval-seed|{maze}|{start[0]},{start[1]}|{goal[0]},{goal[1]}|{trial}") % (2 ** 31 - 1)


def select(oracle_of, per_cell=PER_CELL):
    """oracle_of maps (maze, start, goal) to oracle length for pool pairs. Returns the play order."""
    cells = {(m, b): [] for m in cohort.MAZES for b in range(len(BANDS))}
    for (m, s, g), o in oracle_of.items():
        b = band_of(o)
        if b is not None and in_pool(m, s, g):
            cells[(m, b)].append((m, tuple(s), tuple(g)))
    ranked = {}
    for key, pairs in cells.items():
        if len(pairs) < per_cell:
            raise ValueError(f"cell {key} has {len(pairs)} eligible pairs, fewer than {per_cell}")
        ranked[key] = sorted(pairs, key=lambda p: pick_key(*p))[:per_cell]
    order = []
    for rank in range(per_cell):
        for key in cells:
            m, s, g = ranked[key][rank]
            order.append({"index": len(order), "maze": m, "start": list(s), "goal": list(g), "band": key[1],
                          "oracle": oracle_of[(m, s, g)], "seed": eval_seed(m, s, g)})
    return order
