"""Run seeded episodes on the development slice only. Refuses an existing output directory.

python scripts/run_dev.py --out results/baseline/run-1 --arms none,discounted --strata 1-4,5-8 --per-stratum 4
"""
import argparse
import hashlib
import json
import multiprocessing
import os
import sys
import time

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
from coordexp import upstream  # noqa: E402

upstream.activate()
from coordexp import cohort, episode  # noqa: E402


def parse_strata(text):
    out = []
    for part in text.split(","):
        lo, hi = part.split("-")
        out.append((int(lo), int(hi)))
    return out


def pick(maze, pairs, n):
    """Deterministic choice: the n pairs with the smallest pick hash."""
    key = lambda p: hashlib.sha256(f"pick|{maze}|{p[0]}|{p[1]}".encode()).hexdigest()
    return sorted(pairs, key=key)[:n]


def _oracle(job):
    maze, s, g = job
    return maze, s, g, episode.oracle_length(maze, s, g)


def _play(job):
    maze, arm, s, g, trial, seed, oracle = job
    rec = episode.run_episode(maze, arm, s, g, seed)
    rec.update({"trial": trial, "oracle": oracle})
    return rec


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--arms", required=True)
    ap.add_argument("--strata", required=True, help="inclusive oracle-length ranges, e.g. 1-4,5-8")
    ap.add_argument("--per-stratum", type=int, required=True, help="pairs per maze per stratum")
    ap.add_argument("--trials", type=int, default=1)
    ap.add_argument("--workers", type=int, default=1)
    ap.add_argument("--mazes", default=",".join(cohort.MAZES))
    a = ap.parse_args()

    out = os.path.join(PKG, a.out)
    os.makedirs(out, exist_ok=False)
    arms = a.arms.split(",")
    strata = parse_strata(a.strata)
    mazes = a.mazes.split(",")
    t0 = time.time()

    with multiprocessing.Pool(a.workers) as pool:
        oracle_jobs = [(m, s, g) for m in mazes for s, g in cohort.dev_pairs(m)]
        oracles = pool.map(_oracle, oracle_jobs, chunksize=32)
        oracle_of = {(m, s, g): o for m, s, g, o in oracles}
        chosen = []
        for m in mazes:
            for lo, hi in strata:
                in_stratum = [(s, g) for (mm, s, g), o in oracle_of.items() if mm == m and lo <= o <= hi]
                chosen += [(m, s, g, oracle_of[(m, s, g)]) for s, g in pick(m, in_stratum, a.per_stratum)]
        assert all(cohort.is_dev(m, s, g) for m, s, g, _ in chosen)
        jobs = [(m, arm, s, g, t, cohort.dev_seed(m, s, g, t), o)
                for m, s, g, o in chosen for t in range(a.trials) for arm in arms]
        # longest expected episodes first so the pool does not end on one straggler
        jobs.sort(key=lambda j: -j[6])
        with open(os.path.join(out, "plan.json"), "x") as f:
            json.dump({"arms": arms, "strata": strata, "per_stratum": a.per_stratum, "trials": a.trials,
                       "mazes": mazes, "n_dev_pairs": len(oracle_jobs), "n_jobs": len(jobs),
                       "oracle_counts": {m: {str(o): sum(1 for mm, _, _, oo in oracles if mm == m and oo == o)
                                             for o in sorted({oo for _, _, _, oo in oracles})} for m in mazes},
                       "pairs": [[m, list(s), list(g), o] for m, s, g, o in chosen]}, f, indent=1)
        done = 0
        with open(os.path.join(out, "episodes.jsonl"), "x") as f:
            for rec in pool.imap_unordered(_play, jobs):
                f.write(json.dumps(rec) + "\n")
                f.flush()
                done += 1
                if done % 10 == 0 or done == len(jobs):
                    print(f"{done}/{len(jobs)} episodes, {time.time() - t0:.0f} s", flush=True)
    with open(os.path.join(out, "run.json"), "x") as f:
        json.dump({"command": sys.argv, "workers": a.workers, "wall_seconds": round(time.time() - t0, 1),
                   "episodes": done, "upstream_commit": upstream.PINNED_COMMIT}, f, indent=1)


if __name__ == "__main__":
    main()
