"""Separate validation of extension run 1, written from PROTOCOL.md and the raw run files.

environment/.venv/bin/python validate/validate_extension.py --out results/extension-run-1-validation.json

Imports nothing from coordexp or scripts/. The upstream mhri_intent checkout is imported only to rebuild
each maze's per-player transitions and to call shortest_path_with_turns, as the protocol's validation
scope asks; a separate breadth-first search over the same transitions cross-checks every oracle length.
The bootstrap and sign-flip code is written here with its own random seed, not the producer's seeds.
"""
import argparse
import copy
import gzip
import hashlib
import json
import math
import os
import re
import sys
from collections import Counter, defaultdict, deque

import numpy as np

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RUN = "results/extension/run-1"
ANALYSIS = "results/extension/analysis-run-1.json"
COHORT = "results/eval-cohort.json"
SEAL = "results/freeze.json"
README = "results/extension/README.md"
UPSTREAM_PINS = "environment/upstream-inputs.json"
RECEIPTS = {"tests": "results/extension/receipt-tests-run-1.json.gz", "run": "results/extension/receipt-run-1.json.gz",
            "analysis": "results/extension/receipt-analysis-run-1.json.gz"}

# Every constant below is quoted from PROTOCOL.md.
MAZES = ("0000", "0001", "0002")
EXPOSED = {("0000", (0, 0), (0, 2)), ("0000", (0, 0), (0, 3)), ("0001", (4, 4), (4, 6)), ("0002", (8, 8), (7, 8))}
BANDS = ((5, 8), (9, 12), (13, 10 ** 9))
PER_CELL = 45
ARM = {"A": "none", "B": "discounted", "C": "self_plan"}
CAP = 1000
FLOOR_PAIRS, FLOOR_DISCORDANT, MAX_FAILED_PAIRS = 300, 200, 8
TIE_MARGIN = (0.90, 1.11)
PRECISION_SPAN = 1.22
CPU_BUDGET, WALL_BUDGET = 14400.0, 2400.0
N_BOOT, N_FLIP = 10_000, 20_000
CI_TOL, P_TOL = 0.01, 0.01
OWN_SEED = 4242
TIMING_FIELDS = ("seconds", "wall_seconds", "episode_seconds", "seconds_total", "seconds_per_step")


def sha256_bytes(raw):
    return hashlib.sha256(raw).hexdigest()


def read_bytes(rel):
    with open(os.path.join(PKG, rel), "rb") as f:
        return f.read()


def h8(text):
    return int.from_bytes(hashlib.sha256(text.encode()).digest()[:8], "big")


def pair_key(maze, s, g):
    return f"{maze}|{s[0]},{s[1]}|{g[0]},{g[1]}"


def bucket(maze, s, g):
    return h8("split|" + pair_key(maze, s, g)) % 10


def pick_hash(maze, s, g):
    return hashlib.sha256(("eval-pick|" + pair_key(maze, s, g)).encode()).hexdigest()


def seed_of(maze, s, g, trial=0):
    return h8(f"eval-seed|{pair_key(maze, s, g)}|{trial}") % (2 ** 31 - 1)


def seed_full_digest(maze, s, g, trial=0):
    return int(hashlib.sha256(f"eval-seed|{pair_key(maze, s, g)}|{trial}".encode()).hexdigest(), 16) % (2 ** 31 - 1)


def band_of(oracle):
    for b, (lo, hi) in enumerate(BANDS):
        if lo <= oracle <= hi:
            return b
    return None


def maze_tables(checkout):
    """Oracle length (moves plus control switches, player 0 first) for every ordered pair, two ways."""
    sys.path.insert(0, os.path.join(checkout, "src"))
    from mhri.algos.shortest_path import shortest_path_with_turns
    from mhri.envs.gnomes_at_night import GnomesAtNightEnv9

    actions = {0: "stay_put", 1: "right", 2: "up", 3: "left", 4: "down"}
    env = GnomesAtNightEnv9(train_mazes=list(MAZES))
    tables = {}
    for maze in MAZES:
        env.set_maze(maze)
        n = env.size
        trans = [env.walls_to_transitions(env.one_hot_walls[p]) for p in range(2)]
        cells = [(r, c) for r in range(n) for c in range(n)]
        own = {}
        for s in cells:
            dist, first = {(s, 0): 0}, {s: 0}
            queue = deque([(s, 0)])
            while queue:
                cell, player = queue.popleft()
                d = dist[(cell, player)]
                for nxt in [(c, player) for c in trans[player].get(cell, {}).values()] + [(cell, 1 - player)]:
                    if nxt not in dist:
                        dist[nxt] = d + 1
                        first.setdefault(nxt[0], d + 1)
                        queue.append(nxt)
            for g in cells:
                if g != s:
                    own[(s, g)] = first.get(g)
        upstream = {}
        for (s, g) in own:
            if bucket(maze, s, g) != 0 and (maze, s, g) not in EXPOSED:
                _, acts, _ = shortest_path_with_turns(actions, s, g, trans[0], trans[1], maze_size=(n, n))
                upstream[(s, g)] = len(acts)
        tables[maze] = {"size": n, "own": own, "upstream": upstream}
    return tables


def upstream_hash_check(checkout):
    pins = json.loads(read_bytes(UPSTREAM_PINS))
    bad = []
    for rel, digest in pins["files"].items():
        path = os.path.join(checkout, rel)
        if not os.path.exists(path):
            bad.append(f"missing {rel}")
            continue
        with open(path, "rb") as f:
            if sha256_bytes(f.read()) != digest:
                bad.append(f"changed {rel}")
    return pins, bad


def expected_cohort(tables):
    pool, dev, cells = [], [], defaultdict(list)
    for maze in MAZES:
        for (s, g) in tables[maze]["own"]:
            if bucket(maze, s, g) == 0:
                dev.append((maze, s, g))
            elif (maze, s, g) not in EXPOSED:
                pool.append((maze, s, g))
                b = band_of(tables[maze]["upstream"][(s, g)])
                if b is not None:
                    cells[(maze, b)].append((s, g))
    chosen = {k: sorted(v, key=lambda sg: pick_hash(k[0], *sg))[:PER_CELL] for k, v in cells.items()}
    order = [(m, b, chosen[(m, b)][rank]) for rank in range(PER_CELL) for m in MAZES for b in range(len(BANDS))]
    return {"pool": pool, "dev": dev, "eligible": {f"{m}|{b}": len(v) for (m, b), v in cells.items()},
            "chosen": chosen, "order": order}


class Checks:
    def __init__(self):
        self.items = []

    def add(self, name, ok, detail="", kind="semantic"):
        self.items.append({"name": name, "ok": bool(ok), "detail": detail, "kind": kind})
        return ok

    def failed(self, include_hash=True):
        return [c["name"] for c in self.items if not c["ok"] and (include_hash or c["kind"] != "hash")]


def decimals(x):
    text = repr(float(x))
    return len(text.split(".")[1]) if "." in text and "e" not in text else 6


def rounded_equal(mine, reported):
    return reported is not None and abs(mine - reported) <= 0.6 * 10 ** -decimals(reported) + 1e-12


def load_bundle():
    raw = {rel: read_bytes(rel) for rel in [f"{RUN}/plan.json", f"{RUN}/episodes.jsonl", f"{RUN}/failures.jsonl",
                                             f"{RUN}/run.json", ANALYSIS, COHORT, SEAL, README, "PROTOCOL.md"]}
    return raw


def parse(raw):
    jsonl = lambda b: [json.loads(line) for line in b.decode().splitlines() if line.strip()]
    return {"plan": json.loads(raw[f"{RUN}/plan.json"]), "episodes": jsonl(raw[f"{RUN}/episodes.jsonl"]),
            "failures": jsonl(raw[f"{RUN}/failures.jsonl"]), "run": json.loads(raw[f"{RUN}/run.json"]),
            "analysis": json.loads(raw[ANALYSIS]), "cohort": json.loads(raw[COHORT]), "seal": json.loads(raw[SEAL]),
            "readme": raw[README].decode()}


def gmean_ratio(num, den):
    d = np.log(num) - np.log(den)
    return float(np.exp(d.mean())), d


def strat_boot(d, strata, rng):
    means = np.zeros(N_BOOT)
    for s in np.unique(strata):
        idx = np.flatnonzero(strata == s)
        means += d[idx][rng.integers(0, len(idx), size=(N_BOOT, len(idx)))].sum(axis=1)
    r = np.exp(means / len(d))
    return [float(x) for x in np.percentile(r, [2.5, 97.5])], [float(x) for x in np.percentile(r, [5, 95])]


def cluster_boot(d, mazes, starts, rng):
    tot, cnt = np.zeros(N_BOOT), np.zeros(N_BOOT)
    for m in np.unique(mazes):
        keys = sorted(set(starts[mazes == m]))
        sums = np.array([d[(mazes == m) & (starts == k)].sum() for k in keys])
        sizes = np.array([((mazes == m) & (starts == k)).sum() for k in keys])
        draws = rng.integers(0, len(keys), size=(N_BOOT, len(keys)))
        tot += sums[draws].sum(axis=1)
        cnt += sizes[draws].sum(axis=1)
    r = np.exp(tot / cnt)
    return [float(x) for x in np.percentile(r, [2.5, 97.5])], [float(x) for x in np.percentile(r, [5, 95])]


def sign_flip_p(d, rng):
    obs = abs(d.mean())
    hits = 0
    for start in range(0, N_FLIP, 5000):
        signs = rng.choice(np.array([-1.0, 1.0]), size=(min(5000, N_FLIP - start), len(d)))
        hits += int((np.abs((signs * d).mean(axis=1)) >= obs - 1e-12).sum())
    return (hits + 1) / (N_FLIP + 1)


def classify(n, discordant, ci90, ci95):
    if n < FLOOR_PAIRS or discordant < FLOOR_DISCORDANT:
        return "inconclusive: below a floor"
    if TIE_MARGIN[0] <= ci90[0] and ci90[1] <= TIE_MARGIN[1]:
        return "tie, difference smaller than the margin" if (ci95[0] > 1 or ci95[1] < 1) else "tie"
    if ci95[0] > 1.0:
        return "B fewer steps"
    if ci95[1] < 1.0:
        return "C fewer steps"
    return "inconclusive: interval too wide"


def reading_of(cls, beats_b, beats_c, failed_pairs):
    if failed_pairs > MAX_FAILED_PAIRS or not beats_b:
        return "inconclusive"
    if cls == "B fewer steps" and beats_b:
        return "information"
    if cls.startswith("tie") and beats_b and beats_c:
        return "shaping"
    if cls == "C fewer steps" and beats_c:
        return "own path better"
    return "inconclusive"


def validate(raw, tables, expected, pins_ok, receipts, seed=OWN_SEED):
    c = Checks()
    data = parse(raw)
    plan, eps, fails, run, rep, cohort, seal = (data[k] for k in ("plan", "episodes", "failures", "run", "analysis", "cohort", "seal"))
    hashes = {rel: sha256_bytes(b) for rel, b in raw.items()}

    # Hashes and identities of the inputs.
    c.add("upstream checkout matches environment/upstream-inputs.json", pins_ok[0], pins_ok[1], "hash")
    seal_bad = [rel for rel, dg in seal["files"].items()
                if (sha256_bytes(raw[rel]) if rel in raw else sha256_bytes(read_bytes(rel))) != dg]
    c.add("seal: every sealed file matches results/freeze.json", not seal_bad, ", ".join(seal_bad) or "20 files", "hash")
    c.add("plan cohort_sha256 equals sha256 of results/eval-cohort.json", plan.get("cohort_sha256") == hashes[COHORT], "", "hash")
    c.add("plan seal_sha256 equals sha256 of results/freeze.json", plan.get("seal_sha256") == hashes[SEAL], "", "hash")
    rep_inputs = rep.get("inputs", {})
    bad = [k for k, v in rep_inputs.items() if hashes.get(k) != v]
    c.add("analysis input hashes match the run files", len(rep_inputs) == 4 and not bad, ", ".join(bad), "hash")
    table = dict(re.findall(r"^\|\s*`([^`]+)`\s*\|.*\|\s*`([0-9a-f]{64})`\s*\|\s*$", data["readme"], re.M))
    readme_bad = []
    for name, digest in table.items():
        rel = f"results/extension/{name}"
        if (hashes[rel] if rel in hashes else sha256_bytes(read_bytes(rel))) != digest:
            readme_bad.append(name)
    c.add("README sha256 table matches the files", len(table) == 9 and not readme_bad, ", ".join(readme_bad), "hash")
    for name, rec in receipts.items():
        sealed_mismatch = [os.path.relpath(p, PKG) for p, dg in rec["input_sha256"].items()
                           if os.path.relpath(p, PKG) in seal["files"] and seal["files"][os.path.relpath(p, PKG)] != dg]
        c.add(f"receipt {name}: return code 0, no timeout, sealed inputs as sealed",
              rec["returncode"] == 0 and not rec["timed_out"] and not sealed_mismatch, ", ".join(sealed_mismatch), "hash")

    # Splits and cohort membership.
    n_pairs_all = sum(len(t["own"]) for t in tables.values())
    c.add("19,440 ordered pairs on three 9 by 9 mazes", n_pairs_all == 19440 and all(t["size"] == 9 for t in tables.values()), str(n_pairs_all))
    c.add("development split is 1,917 pairs (bucket 0)", len(expected["dev"]) == 1917, str(len(expected["dev"])))
    c.add("the 4 exposed pairs sit outside bucket 0", all(bucket(*p) != 0 for p in EXPOSED))
    c.add("pool is 17,519 pairs and equals the cohort file", len(expected["pool"]) == 17519 == cohort.get("pool_pairs"),
          f"{len(expected['pool'])} recomputed, {cohort.get('pool_pairs')} in file")
    mism = [(m, s, g) for (m, s, g) in expected["pool"] if tables[m]["upstream"][(s, g)] != tables[m]["own"][(s, g)]]
    c.add("upstream shortest_path_with_turns equals an independent search on every pool pair", not mism, f"{len(mism)} differ")
    c.add("eligible pairs per maze and band equal the cohort file", expected["eligible"] == cohort.get("eligible_by_cell"),
          json.dumps(expected["eligible"], sort_keys=True))
    order = plan.get("order", [])
    sealed_order = cohort.get("order", [])
    c.add("plan order equals the sealed cohort order", order == sealed_order, f"{len(order)} plan, {len(sealed_order)} sealed")
    as_tuple = lambda p: (p["maze"], tuple(p["start"]), tuple(p["goal"]))
    dev_in = [p["index"] for p in order if bucket(*as_tuple(p)) == 0]
    exp_in = [p["index"] for p in order if as_tuple(p) in EXPOSED]
    c.add("no development or exposed pair in the plan", not dev_in and not exp_in, f"dev {dev_in[:5]}, exposed {exp_in[:5]}")
    want = [(m, s, g) for (m, b, (s, g)) in expected["order"]]
    c.add("plan order is the top 45 by eval-pick hash per cell, round robin by rank (maze, then band)",
          [as_tuple(p) for p in order] == want, f"{sum(a != b for a, b in zip([as_tuple(p) for p in order], want))} positions differ")
    cell_ok = all(sum(1 for p in order[:9 * k] if (p["maze"], p.get("band")) == cell) == k
                  for k in (1, 10, 45) for cell in [(m, b) for m in MAZES for b in range(3)])
    c.add("the first 9k pairs hold k pairs per cell (k = 1, 10, 45)", cell_ok)
    bad_fields = [p["index"] for p in order
                  if p.get("oracle") != tables[p["maze"]]["upstream"].get((tuple(p["start"]), tuple(p["goal"])))
                  or p.get("band") != band_of(p.get("oracle", -1))]
    c.add("oracle and band fields recompute", not bad_fields, f"{len(bad_fields)} wrong")
    c.add("index fields run 0 to 404 in order", [p["index"] for p in order] == list(range(len(order))) and len(order) == 405)
    bad_seed = [p["index"] for p in order if p.get("seed") != seed_of(*as_tuple(p))]
    lit = sum(p.get("seed") == seed_full_digest(*as_tuple(p)) for p in order)
    c.add("seeds recompute from eval-seed (first 8 bytes of the digest, mod 2^31 - 1)", not bad_seed,
          f"{len(bad_seed)} wrong; the whole-digest reading of PROTOCOL.md matches {lit} of {len(order)}")

    # Plan and run records.
    c.add("plan arms are none, discounted, self_plan with 405 pairs, 1,215 jobs, no limit",
          plan.get("arms") == list(ARM.values()) and plan.get("pairs") == 405 and plan.get("jobs") == 1215 and plan.get("limit_pairs") is None)
    c.add("plan budget guards equal the protocol", plan.get("cpu_budget_s") == CPU_BUDGET and plan.get("wall_budget_s") == WALL_BUDGET)

    by_idx = {p["index"]: p for p in order}
    seen = Counter((e.get("index"), e.get("arm")) for e in eps)
    dups = [k for k, v in seen.items() if v > 1]
    planned = {(p["index"], a) for p in order for a in ARM.values()}
    missing = sorted(planned - set(seen))
    extra = sorted(set(seen) - planned, key=str)
    c.add("episodes: one line per planned (pair, arm), no duplicates or extras", not dups and not missing and not extra,
          f"{len(eps)} lines, {len(missing)} missing, {len(dups)} duplicated, {len(extra)} extra")
    wrong_id = [(e["index"], e["arm"]) for e in eps if e.get("index") in by_idx and
                (e.get("maze"), tuple(e.get("start", ())), tuple(e.get("goal", ())), e.get("seed")) !=
                (by_idx[e["index"]]["maze"], tuple(by_idx[e["index"]]["start"]), tuple(by_idx[e["index"]]["goal"]), by_idx[e["index"]]["seed"])]
    c.add("every episode carries its pair's maze, start, goal and seed", not wrong_id, f"{len(wrong_id)} wrong")
    bad_val = [(e.get("index"), e.get("arm")) for e in eps
               if not (isinstance(e.get("steps"), int) and 1 <= e["steps"] <= CAP and isinstance(e.get("success"), bool)
                       and (e["success"] or e["steps"] == CAP) and isinstance(e.get("switches"), int) and e["switches"] >= 0
                       and e.get("attempt") in (1, 2))]
    c.add("step counts within 1 to 1,000, failed episodes capped at 1,000, attempts 1 or 2", not bad_val, f"{len(bad_val)} bad: {bad_val[:4]}")
    c.add("failures.jsonl empty and run.json counts agree",
          run.get("failures") == len(fails) and run.get("episodes") == len(eps) and run.get("jobs_planned") == len(planned),
          f"run.json {run.get('episodes')} episodes, {run.get('failures')} failures; files {len(eps)}, {len(fails)}")
    secs = sum(e.get("seconds", 0.0) for e in eps)
    c.add("run.json episode_seconds equals the sum over episodes", abs(round(secs, 1) - run.get("episode_seconds", -1)) <= 0.051,
          f"{secs:.1f} summed, {run.get('episode_seconds')} recorded")
    trip = secs >= CPU_BUDGET or run.get("wall_seconds", 0) >= WALL_BUDGET
    c.add("stopped_by agrees with the budget guards", (run.get("stopped_by") is None) == (not trip),
          f"stopped_by {run.get('stopped_by')}, {secs:.1f} of {CPU_BUDGET} s, {run.get('wall_seconds')} of {WALL_BUDGET} s wall")

    # Prefix rule.
    rec = {(e["index"], e["arm"]): e for e in eps}
    failed_pairs = sorted({f.get("index") for f in fails})
    analysed = []
    for p in order:
        if p["index"] in failed_pairs:
            continue
        if not all((p["index"], a) in rec for a in ARM.values()):
            break
        analysed.append(p)
    c.add("pairs analysed (longest complete prefix) and failures match the report",
          len(analysed) == rep.get("pairs_analysed") and rep.get("pairs_planned") == len(order)
          and rep.get("episodes_recorded") == len(eps) and rep.get("failures_recorded") == len(fails)
          and rep.get("pairs_failed_skipped") == failed_pairs,
          f"{len(analysed)} recomputed, {rep.get('pairs_analysed')} reported")

    # Endpoints.
    steps = {a: np.array([rec[(p["index"], ARM[a])]["steps"] for p in analysed], dtype=float) for a in ARM}
    mazes = np.array([p["maze"] for p in analysed])
    bands = np.array([band_of(p["oracle"]) for p in analysed])
    strata = np.array([f"{m}|{b}" for m, b in zip(mazes, bands)])
    starts = np.array([f"{p['start'][0]},{p['start'][1]}" for p in analysed])
    rng = np.random.default_rng(seed)
    out = {}
    for name, (num, den) in {"C_over_B": ("C", "B"), "B_over_A": ("B", "A"), "C_over_A": ("C", "A")}.items():
        r, d = gmean_ratio(steps[num], steps[den])
        ci95, ci90 = strat_boot(d, strata, rng)
        cl95, cl90 = cluster_boot(d, mazes, starts, rng)
        out[name] = {"n_pairs": len(d), "ratio": r, "ci95": ci95, "ci90": ci90, "cluster_ci95": cl95, "cluster_ci90": cl90,
                     "p_signflip": sign_flip_p(d, rng), "sd_ddof1": float(d.std(ddof=1)), "sd_ddof0": float(d.std(ddof=0)),
                     "num_fewer": int((d < 0).sum()), "num_more": int((d > 0).sum()), "ties": int((d == 0).sum())}
    pb, pc = out["B_over_A"]["p_signflip"], out["C_over_A"]["p_signflip"]
    lo, hi = sorted([("B_over_A", pb), ("C_over_A", pc)], key=lambda t: t[1])
    holm = {lo[0]: min(1.0, 2 * lo[1])}
    holm[hi[0]] = min(1.0, max(holm[lo[0]], hi[1]))
    beats = {k: out[k]["ratio"] < 1 and holm[k] < 0.05 for k in holm}
    prim = out["C_over_B"]
    disc = prim["num_fewer"] + prim["num_more"]
    cls_pair = classify(prim["n_pairs"], disc, prim["ci90"], prim["ci95"])
    cls_cluster = classify(prim["n_pairs"], disc, prim["cluster_ci90"], prim["cluster_ci95"])
    cls = cls_pair if cls_pair == cls_cluster else "inconclusive: sensitive to clustering"
    reading = reading_of(cls, beats["B_over_A"], beats["C_over_A"], len(failed_pairs))

    rp = rep.get("primary", {})
    c.add("identity: primary block equals ratios/C_over_B", all(rp.get(k) == rep.get("ratios", {}).get("C_over_B", {}).get(k)
          for k in ("ratio", "ci95", "ci90", "p_signflip", "num_fewer", "num_more", "ties", "n_pairs")))
    for name, mine in out.items():
        r = rep.get("ratios", {}).get(name, {})
        cl = rep.get("cluster_bootstrap", {}).get(name, {})
        c.add(f"{name}: ratio recomputes", rounded_equal(mine["ratio"], r.get("ratio")), f"{mine['ratio']:.6f} vs {r.get('ratio')}")
        c.add(f"{name}: counts recompute (pairs, fewer, more, ties)",
              [mine[k] for k in ("n_pairs", "num_fewer", "num_more", "ties")] == [r.get(k) for k in ("n_pairs", "num_fewer", "num_more", "ties")],
              f"{[mine[k] for k in ('n_pairs', 'num_fewer', 'num_more', 'ties')]} vs {[r.get(k) for k in ('n_pairs', 'num_fewer', 'num_more', 'ties')]}")
        sd_match = [k for k in ("sd_ddof1", "sd_ddof0") if rounded_equal(mine[k], r.get("sd_log_ratio", -1))]
        c.add(f"{name}: SD of the paired log ratio recomputes", bool(sd_match),
              f"{mine['sd_ddof1']:.6f} (ddof 1), {mine['sd_ddof0']:.6f} (ddof 0) vs {r.get('sd_log_ratio')}; matches {sd_match}")
        ok_ci = all(abs(a - b) <= CI_TOL for a, b in zip(mine["ci95"] + mine["ci90"], r.get("ci95", [9, 9]) + r.get("ci90", [9, 9])))
        c.add(f"{name}: stratified pair bootstrap intervals within 0.01", ok_ci,
              f"95% {[round(x, 4) for x in mine['ci95']]} vs {r.get('ci95')}; 90% {[round(x, 4) for x in mine['ci90']]} vs {r.get('ci90')}")
        ok_cl = all(abs(a - b) <= CI_TOL for a, b in zip(mine["cluster_ci95"] + mine["cluster_ci90"], cl.get("ci95", [9, 9]) + cl.get("ci90", [9, 9])))
        c.add(f"{name}: cluster bootstrap intervals within 0.01", ok_cl,
              f"95% {[round(x, 4) for x in mine['cluster_ci95']]} vs {cl.get('ci95')}; 90% {[round(x, 4) for x in mine['cluster_ci90']]} vs {cl.get('ci90')}")
        c.add(f"{name}: sign-flip p within 0.01", abs(mine["p_signflip"] - r.get("p_signflip", 9)) <= P_TOL,
              f"{mine['p_signflip']:.5f} vs {r.get('p_signflip')}")
    c.add("identity: C/A equals C/B times B/A", abs(out["C_over_A"]["ratio"] - out["C_over_B"]["ratio"] * out["B_over_A"]["ratio"]) < 1e-9)
    c.add("Holm-adjusted p within 0.01 and beats-A decisions equal",
          all(abs(holm[k] - rep.get("holm_p", {}).get(k, 9)) <= P_TOL for k in holm) and beats == rep.get("beats_A_holm"),
          f"{ {k: round(v, 5) for k, v in holm.items()} } vs {rep.get('holm_p')}; beats {beats}")
    c.add("discordant pairs recompute", disc == rp.get("discordant_pairs"), f"{disc} vs {rp.get('discordant_pairs')}")
    c.add("class from the decision table equals the report (pair and cluster bootstrap)",
          cls_pair == rp.get("class_pair_bootstrap") and cls_cluster == rp.get("class_cluster_bootstrap") and cls == rep.get("primary_class"),
          f"pair '{cls_pair}', cluster '{cls_cluster}' vs '{rp.get('class_pair_bootstrap')}', '{rp.get('class_cluster_bootstrap')}'")
    c.add("reading equals the report", reading == rep.get("reading"), f"'{reading}' vs '{rep.get('reading')}'")
    excl = prim["ci95"][0] > 1 or prim["ci95"][1] < 1
    span = prim["ci95"][1] / prim["ci95"][0]
    c.add("ci95_excludes_1 and precision target recompute", excl == rp.get("ci95_excludes_1") and (span <= PRECISION_SPAN) == rp.get("precision_target_met"),
          f"span {span:.4f}")

    # Secondary measures.
    d_cb = np.log(steps["C"]) - np.log(steps["B"])
    sec_bad = []
    for b in range(3):
        sel = bands == b
        got = rep.get("by_band", {}).get(str(b), {})
        if not (int(sel.sum()) == got.get("n") and rounded_equal(float(np.exp(d_cb[sel].mean())), got.get("C_over_B"))):
            sec_bad.append(f"band {b}")
    for m in MAZES:
        got = rep.get("by_maze", {}).get(m, {})
        if not (int((mazes == m).sum()) == got.get("n") and rounded_equal(float(np.exp(d_cb[mazes == m].mean())), got.get("C_over_B"))):
            sec_bad.append(f"maze {m}")
        if not rounded_equal(float(np.exp(d_cb[mazes != m].mean())), rep.get("leave_one_maze_out_C_over_B", {}).get(m)):
            sec_bad.append(f"leave out {m}")
    c.add("R by band, by maze and leaving one maze out recompute", not sec_bad, ", ".join(sec_bad))
    arm_bad, by_arm = [], {}
    for a, label in ARM.items():
        e = [rec[(p["index"], label)] for p in analysed]
        st = np.array([x["steps"] for x in e], dtype=float)
        sw = np.array([x["switches"] for x in e], dtype=float)
        sec = sum(x["seconds"] for x in e)
        by_arm[label] = {"gmean_steps": float(np.exp(np.log(st).mean())), "gmean_switches_plus_1": float(np.exp(np.log(sw + 1).mean())),
                         "successes": sum(x["success"] for x in e), "n": len(e), "seconds_total": sec, "seconds_per_step": sec / st.sum()}
        got = rep.get("by_arm", {}).get(label, {})
        for k, v in by_arm[label].items():
            if not (v == got.get(k) if isinstance(v, int) else rounded_equal(v, got.get(k))):
                arm_bad.append(f"{label} {k}")
    c.add("by-arm geometric means, successes and costs recompute", not arm_bad, ", ".join(arm_bad))
    c_only = sum(rec[(p["index"], "self_plan")]["success"] and not rec[(p["index"], "discounted")]["success"] for p in analysed)
    b_only = sum(rec[(p["index"], "discounted")]["success"] and not rec[(p["index"], "self_plan")]["success"] for p in analysed)
    sc = rep.get("success_C_vs_B", {})
    c.add("success discordance C vs B recomputes; McNemar skipped under 10", [c_only, b_only] == [sc.get("C_only"), sc.get("B_only")]
          and ((c_only + b_only < 10) == (sc.get("exact_mcnemar_p") is None)), f"C only {c_only}, B only {b_only}")

    recomputed = {"primary_endpoint": round(prim["ratio"], 6), "pairs_analysed": len(analysed), "discordant_pairs": disc,
                  "class": cls, "reading": reading, "holm_p": {k: round(v, 6) for k, v in holm.items()},
                  "ratios": {k: {kk: (round(vv, 6) if isinstance(vv, float) else [round(x, 4) for x in vv] if isinstance(vv, list) else vv)
                                 for kk, vv in v.items()} for k, v in out.items()},
                  "by_arm": {k: {kk: round(vv, 4) if isinstance(vv, float) else vv for kk, vv in v.items()} for k, v in by_arm.items()},
                  "success_C_only": c_only, "success_B_only": b_only, "bootstrap_seed": seed}
    return c, recomputed, hashes


def with_changes(raw, plan=None, episodes=None, analysis=None):
    new = dict(raw)
    if plan is not None:
        new[f"{RUN}/plan.json"] = json.dumps(plan, indent=1).encode()
    if episodes is not None:
        new[f"{RUN}/episodes.jsonl"] = "".join(json.dumps(e) + "\n" for e in episodes).encode()
    if analysis is not None:
        new[ANALYSIS] = json.dumps(analysis, indent=1).encode()
    return new


def corruptions(raw, expected, tables):
    data = parse(raw)
    plan, eps, rep = data["plan"], data["episodes"], data["analysis"]
    out = []

    p = copy.deepcopy(plan)
    p["order"][0], p["order"][1] = p["order"][1], p["order"][0]
    p["order"][0]["index"], p["order"][1]["index"] = 0, 1
    e = copy.deepcopy(eps)
    for x in e:
        if x["index"] in (0, 1):
            x["index"] = 1 - x["index"]
    out.append(("reorder: two pairs swapped in the play order, episodes relabelled to match", with_changes(raw, plan=p, episodes=e)))

    e = copy.deepcopy(eps)
    cs = [x for x in e if x["arm"] == "self_plan"]
    cs[0]["index"], cs[1]["index"] = cs[1]["index"], cs[0]["index"]
    out.append(("reorder: two self_plan results attached to each other's pairs", with_changes(raw, episodes=e)))

    e = copy.deepcopy(eps)
    target = next(x for x in e if x["arm"] == "discounted" and x["success"] and x["steps"] < CAP - 25)
    target["steps"] += 25
    out.append(("score change: one B step count raised by 25", with_changes(raw, episodes=e)))

    e = copy.deepcopy(eps)
    flip = {p_["index"] for p_ in plan["order"][:20]}
    for x in e:
        if x["index"] in flip and x["arm"] in ("discounted", "self_plan"):
            x["arm"] = "self_plan" if x["arm"] == "discounted" else "discounted"
    out.append(("label flip: B and C arm labels swapped on 20 pairs", with_changes(raw, episodes=e)))

    e = copy.deepcopy(eps)
    target = next(x for x in e if x["success"] and x["steps"] < CAP)
    target["success"] = False
    out.append(("label flip: success set false on a finished episode", with_changes(raw, episodes=e)))

    def replace_last(new_pair, label):
        p = copy.deepcopy(plan)
        last = p["order"][-1]
        m, s, g = new_pair
        last.update({"maze": m, "start": list(s), "goal": list(g), "seed": seed_of(m, s, g)})
        e = copy.deepcopy(eps)
        for x in e:
            if x["index"] == last["index"]:
                x.update({"maze": m, "start": list(s), "goal": list(g), "seed": last["seed"]})
        return (label, with_changes(raw, plan=p, episodes=e))

    last = plan["order"][-1]
    m, b = last["maze"], last["band"]
    dev_same_cell = next((mm, s, g) for (mm, s, g) in expected["dev"]
                         if mm == m and band_of(tables[mm]["own"][(s, g)]) == b)
    out.append(replace_last(dev_same_cell, "membership change: development pair put in place of a cohort pair"))
    chosen = set(expected["chosen"][(m, b)])
    outside = next((m, s, g) for (mm, s, g) in expected["pool"] if mm == m and (s, g) not in chosen
                   and band_of(tables[m]["upstream"][(s, g)]) == b)
    out.append(replace_last(outside, "membership change: eligible pool pair outside the top 45 put in"))

    e = [x for x in eps if not (x["index"] == plan["order"][-1]["index"] and x["arm"] == "self_plan")]
    out.append(("missing arm: one self_plan episode deleted", with_changes(raw, episodes=e)))

    p = copy.deepcopy(plan)
    p["order"][5]["seed"] += 1
    e = copy.deepcopy(eps)
    for x in e:
        if x["index"] == p["order"][5]["index"]:
            x["seed"] = p["order"][5]["seed"]
    out.append(("changed seed: one pair's seed edited in the plan and its episodes", with_changes(raw, plan=p, episodes=e)))

    a = copy.deepcopy(rep)
    a["primary"]["ratio"] = round(a["primary"]["ratio"] - 0.01, 4)
    a["ratios"]["C_over_B"]["ratio"] = a["primary"]["ratio"]
    out.append(("reported value changed: primary ratio lowered by 0.01 in the analysis file", with_changes(raw, analysis=a)))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--checkout", default=os.environ.get("MHRI_CHECKOUT", os.path.join(PKG, "private/src-clone/mhri_intent")))
    a = ap.parse_args()
    out_path = os.path.join(PKG, a.out)
    if os.path.exists(out_path):
        sys.exit(f"refusing: {a.out} exists")
    pins, pin_bad = upstream_hash_check(a.checkout)
    tables = maze_tables(a.checkout)
    expected = expected_cohort(tables)
    receipts = {}
    for name, rel in RECEIPTS.items():
        with gzip.open(os.path.join(PKG, rel)) as f:
            receipts[name] = json.load(f)
    raw = load_bundle()
    pins_ok = (not pin_bad, ", ".join(pin_bad) or f"13 files at {pins['commit'][:7]}")
    checks, recomputed, hashes = validate(raw, tables, expected, pins_ok, receipts)
    tests = []
    for name, bad_raw in corruptions(raw, expected, tables):
        cc, _, _ = validate(bad_raw, tables, expected, pins_ok, receipts)
        tests.append({"name": name, "rejected": bool(cc.failed()), "rejected_without_hash_checks": bool(cc.failed(include_hash=False)),
                      "failed_checks": cc.failed()})
    record = {"validator": "validate/validate_extension.py", "label": "separately implemented local validation",
              "inputs": {rel: hashes[rel] for rel in sorted(hashes)},
              "passed": not checks.failed() and all(t["rejected"] for t in tests),
              "checks": [{k: v for k, v in x.items() if k != "kind"} for x in checks.items],
              "corruption_tests": tests, "recomputed": recomputed,
              "upstream": {"checkout": os.path.relpath(a.checkout, PKG), "commit": pins["commit"]},
              "notes": [
                  "PROTOCOL.md does not spell the split-bucket string. The validator takes 'split|maze|r,c|r,c' and the "
                  "first-8-bytes reading from the definition lines of src/coordexp/cohort.py, read as text and not imported.",
                  "PROTOCOL.md gives the seed as sha256(...) mod 2^31 minus 1. The sealed seeds equal the first 8 bytes of the "
                  "digest, big-endian, mod 2^31 - 1; the whole-digest reading matches 0 of 405. A wording gap, not a data fault.",
                  "Oracle length is taken as moves plus control switches with player 0 moving first, the cost that upstream "
                  "shortest_path_with_turns minimises. PROTOCOL.md does not define it; all 405 sealed oracle values and the 9 "
                  "eligible-pair counts recompute under it.",
                  "Not blind: the writer of this validator had read the stage 9 notes, which quote the headline ratios, before "
                  "writing it. Every value is recomputed from the raw files first and compared with analysis-run-1.json after.",
                  "Bootstrap and sign-flip use seed 4242, not the producer's seeds, so interval and p agreement is a Monte Carlo "
                  "check within the protocol's 0.01, and exact agreement is not expected."]}
    with open(out_path, "x") as f:
        json.dump(record, f, indent=1)
        f.write("\n")
    print(f"checks {sum(x['ok'] for x in checks.items)}/{len(checks.items)} ok; corruptions rejected "
          f"{sum(t['rejected'] for t in tests)}/{len(tests)} (without hash checks {sum(t['rejected_without_hash_checks'] for t in tests)}); "
          f"passed={record['passed']}")
    for x in checks.items:
        if not x["ok"]:
            print("FAILED:", x["name"], "|", x["detail"])
    return 0 if record["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
