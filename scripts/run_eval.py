"""Play the sealed evaluation cohort for arms A, B and C, as fixed in PROTOCOL.md.

python scripts/run_eval.py --out results/extension/run-1 --workers 12

Refuses to start if the seal does not match, if the output directory exists, or if the cohort rule
no longer reproduces results/eval-cohort.json. Writes plan.json, episodes.jsonl (one line per finished
episode), failures.jsonl and run.json, each in exclusive mode.
"""
import argparse
import concurrent.futures as cf
import json
import os
import sys
import time
import traceback

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
from coordexp import guard, upstream  # noqa: E402

upstream.activate()
from coordexp import episode, evaluation  # noqa: E402
from prt import integrity  # noqa: E402  (on sys.path through guard)

COHORT_FILE = "results/eval-cohort.json"
CPU_BUDGET = 14400.0  # summed episode seconds: the plan's 4-hour cap
WALL_BUDGET = 2400.0
WINDOW = 2  # jobs in flight per worker


def _oracle(pair):
    return episode.oracle_length(*pair)


def _play(job):
    index, maze, arm, start, goal, seed = job
    err = None
    for attempt in (1, 2):
        try:
            rec = episode.run_episode(maze, arm, start, goal, seed)
            rec.update({"index": index, "attempt": attempt})
            return rec, None
        except Exception:
            err = traceback.format_exc()
    return None, {"index": index, "arm": arm, "maze": maze, "start": start, "goal": goal, "seed": seed, "error": err}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--workers", type=int, default=12)
    ap.add_argument("--seal", default="results/freeze.json")
    ap.add_argument("--limit-pairs", type=int, default=None, help="play only the first N pairs of the order")
    a = ap.parse_args()

    problems = guard.preflight(PKG, [a.out], a.seal)
    if problems:
        sys.exit("refusing to start: " + "; ".join(problems))
    with open(os.path.join(PKG, COHORT_FILE)) as f:
        sealed = json.load(f)
    t0 = time.time()
    with cf.ProcessPoolExecutor(a.workers) as ex:
        pairs = evaluation.pool_pairs()
        oracle_of = dict(zip(pairs, ex.map(_oracle, pairs, chunksize=256)))
        if evaluation.select(oracle_of) != sealed["order"]:
            sys.exit(f"refusing to start: the cohort rule does not reproduce {COHORT_FILE}")
        order = sealed["order"][:a.limit_pairs] if a.limit_pairs else sealed["order"]
        jobs = [(p["index"], p["maze"], arm, p["start"], p["goal"], p["seed"]) for p in order for arm in evaluation.ARMS]

        out = os.path.join(PKG, a.out)
        os.makedirs(out, exist_ok=False)
        with integrity.open_new(os.path.join(out, "plan.json")) as f:
            json.dump({"arms": list(evaluation.ARMS), "pairs": len(order), "jobs": len(jobs), "limit_pairs": a.limit_pairs,
                       "cohort_sha256": integrity.sha256_file(os.path.join(PKG, COHORT_FILE)),
                       "seal_sha256": integrity.sha256_file(os.path.join(PKG, a.seal)),
                       "cpu_budget_s": CPU_BUDGET, "wall_budget_s": WALL_BUDGET, "order": order}, f, indent=1)

        todo = iter(jobs)
        pending = set()
        done = failed = 0
        cpu = 0.0
        stopped_by = None

        def submit():
            job = next(todo, None)
            if job is not None:
                pending.add(ex.submit(_play, job))

        for _ in range(WINDOW * a.workers):
            submit()
        with integrity.open_new(os.path.join(out, "episodes.jsonl")) as ep, \
                integrity.open_new(os.path.join(out, "failures.jsonl")) as fl:
            while pending:
                finished, _ = cf.wait(pending, return_when=cf.FIRST_COMPLETED)
                for fut in finished:
                    pending.discard(fut)
                    rec, fail = fut.result()
                    if rec is not None:
                        ep.write(json.dumps(rec) + "\n")
                        ep.flush()
                        cpu += rec["seconds"]
                        done += 1
                    else:
                        fl.write(json.dumps(fail) + "\n")
                        fl.flush()
                        failed += 1
                    if stopped_by is None and cpu >= CPU_BUDGET:
                        stopped_by = "cpu budget"
                    if stopped_by is None and time.time() - t0 >= WALL_BUDGET:
                        stopped_by = "wall budget"
                    if stopped_by is None:
                        submit()
                    if (done + failed) % 30 == 0:
                        print(f"{done + failed}/{len(jobs)} episodes, {time.time() - t0:.0f} s", flush=True)
    with integrity.open_new(os.path.join(out, "run.json")) as f:
        json.dump({"command": sys.argv, "workers": a.workers, "wall_seconds": round(time.time() - t0, 1),
                   "episode_seconds": round(cpu, 1), "episodes": done, "failures": failed, "jobs_planned": len(jobs),
                   "stopped_by": stopped_by, "upstream_commit": upstream.PINNED_COMMIT}, f, indent=1)
    print(f"done: {done} episodes, {failed} failures, stopped_by={stopped_by}")


if __name__ == "__main__":
    main()
