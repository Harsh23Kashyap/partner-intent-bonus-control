"""Analysis fixed in PROTOCOL.md (Analysis plan): pure functions over the plan and episode records."""
import math

import numpy as np

MAZES = ("0000", "0001", "0002")
ARMS = ("none", "discounted", "self_plan")
COMPARISONS = {"C_over_B": ("self_plan", "discounted"), "B_over_A": ("discounted", "none"), "C_over_A": ("self_plan", "none")}
MARGIN = (0.90, 1.11)
MIN_PAIRS = 300
MIN_DISCORDANT = 200
PRECISION_TARGET = 1.22  # upper over lower bound of the 95 percent interval for C over B
BOOT = 10000
BOOT_SEED = 20261201
PERM = 20000
PERM_SEED = 20261202
ALPHA = 0.05
MAX_FAILED_FRACTION = 0.02


def index_episodes(episodes):
    have = {}
    for r in episodes:
        have.setdefault(r["index"], {})[r["arm"]] = r
    return have


def complete_prefix(order, have, failed=frozenset(), arms=ARMS):
    """Pairs analysed: the longest prefix of the play order whose pairs have every arm. Failed pairs are skipped."""
    kept, skipped = [], []
    for p in order:
        i = p["index"]
        if i in failed:
            skipped.append(i)
            continue
        if not all(a in have.get(i, {}) for a in arms):
            break
        kept.append(i)
    return kept, skipped


def log_ratios(have, kept, num, den):
    return np.array([math.log(have[i][num]["steps"]) - math.log(have[i][den]["steps"]) for i in kept])


def stratified_boot(d, cells, seed, n_boot=BOOT):
    """Bootstrap means of d, resampling pairs within each cell so cell sizes stay fixed."""
    rng = np.random.default_rng(seed)
    totals = np.zeros(n_boot)
    for c in sorted(set(cells.tolist())):
        idx = np.flatnonzero(cells == c)
        totals += d[idx][rng.integers(0, len(idx), size=(n_boot, len(idx)))].sum(axis=1)
    return totals / len(d)


def cluster_boot(d, mazes, clusters, seed, n_boot=BOOT):
    """Bootstrap means of d, resampling (maze, start cell) clusters within each maze."""
    rng = np.random.default_rng(seed)
    totals, counts = np.zeros(n_boot), np.zeros(n_boot)
    for m in sorted(set(mazes.tolist())):
        names = sorted(set(clusters[mazes == m].tolist()))
        sums = np.array([d[clusters == c].sum() for c in names])
        sizes = np.array([(clusters == c).sum() for c in names])
        draw = rng.integers(0, len(names), size=(n_boot, len(names)))
        totals += sums[draw].sum(axis=1)
        counts += sizes[draw].sum(axis=1)
    return totals / counts


def signflip_p(d, seed, n=PERM):
    """Two-sided sign-flip permutation p-value for a mean paired log ratio of zero."""
    rng = np.random.default_rng(seed)
    obs = abs(d.mean())
    null = np.abs((rng.choice([-1.0, 1.0], size=(n, len(d))) * d).mean(axis=1))
    return float((1 + (null >= obs - 1e-12).sum()) / (n + 1))


def holm(pvals):
    names = sorted(pvals, key=pvals.get)
    out, running = {}, 0.0
    for k, name in enumerate(names):
        running = max(running, min(1.0, (len(names) - k) * pvals[name]))
        out[name] = running
    return out


def interval(boots, level):
    tail = (100 - level) / 2
    lo, hi = np.exp(np.percentile(boots, [tail, 100 - tail]))
    return [round(float(lo), 4), round(float(hi), 4)]


def ratio_summary(d, boots, p):
    return {"n_pairs": int(len(d)), "ratio": round(float(math.exp(d.mean())), 4),
            "ci95": interval(boots, 95), "ci90": interval(boots, 90), "p_signflip": round(p, 5),
            "sd_log_ratio": round(float(d.std(ddof=1)), 4), "num_fewer": int((d < 0).sum()),
            "num_more": int((d > 0).sum()), "ties": int((d == 0).sum())}


def classify(ci95, ci90, n_pairs, n_discordant, margin=MARGIN):
    """Primary classification of C over B (PROTOCOL.md, Analysis plan, decision table)."""
    if n_pairs < MIN_PAIRS:
        return "inconclusive: fewer than the minimum pairs"
    if n_discordant < MIN_DISCORDANT:
        return "inconclusive: fewer than the minimum discordant pairs"
    if margin[0] <= ci90[0] and ci90[1] <= margin[1]:
        return "tie"
    if ci95[0] > 1.0:
        return "B fewer steps"
    if ci95[1] < 1.0:
        return "C fewer steps"
    return "inconclusive: interval too wide"


def reading(primary, beats_a):
    """The mechanism reading from the primary class and the Holm-adjusted comparisons against A."""
    if primary.startswith("inconclusive"):
        return "inconclusive"
    if not beats_a["B_over_A"]:
        return "inconclusive: B did not beat A on this cohort"
    if primary == "B fewer steps":
        return "information"
    if primary == "tie":
        return "shaping" if beats_a["C_over_A"] else "inconclusive: C did not beat A"
    return "own path better" if beats_a["C_over_A"] else "inconclusive: C did not beat A"


def gmean(xs):
    return round(float(math.exp(np.mean(np.log(xs)))), 3)


def exact_mcnemar(b, c):
    n = b + c
    if n == 0:
        return 1.0
    return min(1.0, 2 * sum(math.comb(n, k) for k in range(min(b, c) + 1)) / 2 ** n)


def analyze(order, episodes, failures):
    have = index_episodes(episodes)
    failed = frozenset(f["index"] for f in failures)
    kept, skipped = complete_prefix(order, have, failed)
    meta = {p["index"]: p for p in order}
    out = {"pairs_planned": len(order), "pairs_analysed": len(kept), "pairs_failed_skipped": skipped,
           "episodes_recorded": len(episodes), "failures_recorded": len(failures)}
    if len(kept) < 2:
        out.update({"primary_class": "inconclusive: fewer than the minimum pairs", "reading": "inconclusive"})
        return out
    cells = np.array([MAZES.index(meta[i]["maze"]) * 3 + meta[i]["band"] for i in kept])
    mazes = np.array([meta[i]["maze"] for i in kept])
    clusters = np.array([f"{meta[i]['maze']}|{meta[i]['start'][0]},{meta[i]['start'][1]}" for i in kept])
    ratios, cluster_ci = {}, {}
    for k, (name, (num, den)) in enumerate(COMPARISONS.items()):
        d = log_ratios(have, kept, num, den)
        ratios[name] = ratio_summary(d, stratified_boot(d, cells, BOOT_SEED + k), signflip_p(d, PERM_SEED + k))
        cb = cluster_boot(d, mazes, clusters, BOOT_SEED + 10 + k)
        cluster_ci[name] = {"ci95": interval(cb, 95), "ci90": interval(cb, 90)}
    p_adj = holm({n: ratios[n]["p_signflip"] for n in ("B_over_A", "C_over_A")})
    beats_a = {n: ratios[n]["ratio"] < 1 and p_adj[n] < ALPHA for n in p_adj}
    cb_ = ratios["C_over_B"]
    discordant = cb_["num_fewer"] + cb_["num_more"]
    by_pair = classify(cb_["ci95"], cb_["ci90"], len(kept), discordant)
    by_cluster = classify(cluster_ci["C_over_B"]["ci95"], cluster_ci["C_over_B"]["ci90"], len(kept), discordant)
    primary = by_pair if by_pair == by_cluster else "inconclusive: sensitive to clustering"
    if len(skipped) > MAX_FAILED_FRACTION * len(order):
        primary = "inconclusive: more than 2 percent of pairs failed"
    out.update({
        "primary": {"endpoint": "C over B, ratio of geometric-mean steps", **cb_, "discordant_pairs": discordant,
                    "ci95_excludes_1": cb_["ci95"][0] > 1 or cb_["ci95"][1] < 1,
                    "class_pair_bootstrap": by_pair, "class_cluster_bootstrap": by_cluster,
                    "precision_target_met": cb_["ci95"][1] / cb_["ci95"][0] <= PRECISION_TARGET},
        "primary_class": primary, "reading": reading(primary, beats_a),
        "ratios": ratios, "cluster_bootstrap": cluster_ci, "holm_p": {n: round(v, 5) for n, v in p_adj.items()},
        "beats_A_holm": beats_a})
    d_cb = log_ratios(have, kept, "self_plan", "discounted")
    out["by_band"] = {str(b): {"n": int((cells % 3 == b).sum()), "C_over_B": round(float(math.exp(d_cb[cells % 3 == b].mean())), 4)}
                      for b in range(3) if (cells % 3 == b).any()}
    out["by_maze"] = {m: {"n": int((mazes == m).sum()), "C_over_B": round(float(math.exp(d_cb[mazes == m].mean())), 4)}
                      for m in MAZES if (mazes == m).any()}
    out["leave_one_maze_out_C_over_B"] = {m: round(float(math.exp(d_cb[mazes != m].mean())), 4)
                                          for m in MAZES if (mazes != m).any()}
    rows = {a: [have[i][a] for i in kept] for a in ARMS}
    out["by_arm"] = {a: {"gmean_steps": gmean([r["steps"] for r in rs]),
                         "gmean_switches_plus_1": gmean([r["switches"] + 1 for r in rs]),
                         "successes": sum(r["success"] for r in rs), "n": len(rs),
                         "seconds_total": round(sum(r["seconds"] for r in rs), 1),
                         "seconds_per_step": round(sum(r["seconds"] for r in rs) / sum(r["steps"] for r in rs), 4)}
                     for a, rs in rows.items()}
    c_only = sum(1 for i in kept if have[i]["self_plan"]["success"] and not have[i]["discounted"]["success"])
    b_only = sum(1 for i in kept if have[i]["discounted"]["success"] and not have[i]["self_plan"]["success"])
    out["success_C_vs_B"] = {"C_only": c_only, "B_only": b_only,
                             "exact_mcnemar_p": round(exact_mcnemar(c_only, b_only), 5) if c_only + b_only >= 10 else None}
    return out
