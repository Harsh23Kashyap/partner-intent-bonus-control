"""Fixed rules for mazes, the development slice and per-episode seeds.

These rules were written before any episode ran. The development slice is every ordered start and goal
pair whose hash lands in bucket 0 of 10; the other nine buckets form the evaluation pool, which no
development run may touch. Seeds come from a hash, so every arm gets the same seed for the same pair
and trial.
"""
import hashlib
import itertools

MAZES = ("0000", "0001", "0002")  # GnomesAtNightEnv9 default train_mazes[:3], each 9 by 9
CELLS = [(i, j) for i in range(9) for j in range(9)]
DEV_BUCKET = 0
N_BUCKETS = 10


def _h(text):
    return int.from_bytes(hashlib.sha256(text.encode()).digest()[:8], "big")


def bucket(maze, start, goal):
    return _h(f"split|{maze}|{start[0]},{start[1]}|{goal[0]},{goal[1]}") % N_BUCKETS


def all_pairs(maze):
    return [(s, g) for s, g in itertools.product(CELLS, CELLS) if s != g]


def dev_pairs(maze):
    return [(s, g) for s, g in all_pairs(maze) if bucket(maze, s, g) == DEV_BUCKET]


def is_dev(maze, start, goal):
    return bucket(maze, tuple(start), tuple(goal)) == DEV_BUCKET


def dev_seed(maze, start, goal, trial):
    return _h(f"dev-seed|{maze}|{start[0]},{start[1]}|{goal[0]},{goal[1]}|{trial}") % (2 ** 31 - 1)
