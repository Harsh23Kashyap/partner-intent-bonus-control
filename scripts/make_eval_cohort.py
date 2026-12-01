"""Write the evaluation cohort list from the rule in src/coordexp/evaluation.py. No episode is played.

python scripts/make_eval_cohort.py results/eval-cohort.json
"""
import json
import multiprocessing
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
from coordexp import upstream  # noqa: E402

upstream.activate()
from coordexp import episode, evaluation  # noqa: E402


def _oracle(pair):
    return episode.oracle_length(*pair)


def build(workers=8):
    pairs = evaluation.pool_pairs()
    with multiprocessing.Pool(workers) as pool:
        oracles = pool.map(_oracle, pairs, chunksize=256)
    oracle_of = dict(zip(pairs, oracles))
    counts = {}
    for (m, _, _), o in oracle_of.items():
        b = evaluation.band_of(o)
        if b is not None:
            counts[f"{m}|{b}"] = counts.get(f"{m}|{b}", 0) + 1
    return {"rule": "src/coordexp/evaluation.py", "pool_pairs": len(pairs), "eligible_by_cell": counts,
            "per_cell": evaluation.PER_CELL, "order": evaluation.select(oracle_of)}


def main(out_path):
    record = build()
    with open(os.path.join(PKG, out_path), "x") as f:
        json.dump(record, f, indent=1)
    print(json.dumps({k: v for k, v in record.items() if k != "order"}, indent=1), f"pairs: {len(record['order'])}")


if __name__ == "__main__":
    main(sys.argv[1])
