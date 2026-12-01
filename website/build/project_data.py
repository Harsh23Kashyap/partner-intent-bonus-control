"""Write public/data.json from validated results only.

Fails if the validation did not pass, if any input it covers changed since, or if an upstream maze layout
differs from its pin in environment/upstream-inputs.json.
"""
import ast
import hashlib
import json
import math
import os

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")
VALIDATION = "results/extension-run-1-validation.json"
EPISODES = "results/extension/run-1/episodes.jsonl"
COHORT = "results/eval-cohort.json"
ANALYSIS = "results/extension/analysis-run-1.json"
UPSTREAM = os.path.join(PKG, "private", "src-clone", "mhri_intent")
MAZES = ("0000", "0001", "0002")
ARMS = (("none", "A", "No-Intent"), ("discounted", "B", "IntentMCTS"), ("self_plan", "C", "Control"))


def sha256(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def load(rel):
    with open(os.path.join(PKG, rel)) as f:
        return json.load(f)


def check_validation():
    rec = load(VALIDATION)
    assert rec["passed"] is True, f"{VALIDATION} did not pass"
    for rel, digest in rec["inputs"].items():
        assert sha256(os.path.join(PKG, rel)) == digest, f"{rel} changed after {VALIDATION}"
    for rel in (EPISODES, COHORT, ANALYSIS):
        assert rel in rec["inputs"], f"{rel} is not covered by {VALIDATION}"
    return rec


def tie_margin():
    # Read the sealed constant as text so the site build never imports study code.
    with open(os.path.join(PKG, "src", "coordexp", "analysis.py")) as f:
        for node in ast.parse(f.read()).body:
            if isinstance(node, ast.Assign) and any(getattr(t, "id", "") == "MARGIN" for t in node.targets):
                return list(ast.literal_eval(node.value))
    raise AssertionError("MARGIN not found in src/coordexp/analysis.py")


def maze_walls(maze_id, pins):
    rel = f"src/mhri/envs/maze_layouts/{maze_id}.json"
    path = os.path.join(UPSTREAM, rel)
    assert sha256(path) == pins[rel], f"{rel} differs from its pin"
    with open(path) as f:
        layout = json.load(f)
    sides = {}
    for side, key in (("p1", "p1-walls"), ("p2", "p2-walls")):
        # Same decoding as upstream encode_walls_as_one_hot: v[row][col] is a wall right of the cell, h[row][col] below it.
        v = [[0] * 8 for _ in range(9)]
        h = [[0] * 9 for _ in range(8)]
        for wall in layout[key]:
            x, y = wall["from"]["x"], wall["from"]["y"]
            if wall["from"]["y"] == wall["to"]["y"]:
                v[y][x] = 1
            else:
                h[y][x] = 1
        sides[side] = {"v": ["".join(map(str, r)) for r in v], "h": ["".join(map(str, r)) for r in h]}
    return {**sides, "sha256": pins[rel]}


def ratio_block(r, keys):
    out = {}
    for k in keys:
        val = r[k]
        out[k] = [round(v, 3) for v in val] if isinstance(val, list) else round(val, 3)
    out["text"] = {k: ([f"{v:.3f}" for v in out[k]] if isinstance(out[k], list) else f"{out[k]:.3f}") for k in keys}
    return out


def example_pair(pairs, target):
    best = None
    for p in pairs:
        b, c = p["arms"]["discounted"]["steps"], p["arms"]["self_plan"]["steps"]
        if b == c:
            continue
        gap = abs(math.log(c / b) - math.log(target))
        if best is None or gap < best[0]:
            best = (gap, p["i"])
    return best[1]


def build():
    rec = check_validation()
    pins = load("environment/upstream-inputs.json")
    cohort, analysis = load(COHORT), load(ANALYSIS)
    episodes = {}
    with open(os.path.join(PKG, EPISODES)) as f:
        for line in f:
            e = json.loads(line)
            episodes[(e["index"], e["arm"])] = e
    pairs = []
    for row in cohort["order"]:
        arms = {}
        for key, _, _ in ARMS:
            e = episodes[(row["index"], key)]
            assert (e["maze"], e["start"], e["goal"], e["seed"]) == (row["maze"], row["start"], row["goal"], row["seed"]), f"pair {row['index']} {key} disagrees with the cohort"
            arms[key] = {"steps": e["steps"], "switches": e["switches"], "success": e["success"]}
        pairs.append({"i": row["index"], "maze": row["maze"], "start": row["start"], "goal": row["goal"], "band": row["band"],
                      "oracle": row["oracle"], "seed": row["seed"], "arms": arms})
    assert len(pairs) == analysis["pairs_analysed"] == len(episodes) // len(ARMS)
    ratios = analysis["ratios"]
    claims = load("claims.json")["claims"]
    data = {
        "schema": 1,
        "package_version": "1.0.0",
        "mode": "saved replay of recorded episodes",
        "claims": [{k: c[k] for k in ("id", "text", "display_values", "label")} for c in claims],
        "result": {
            "pairs_analysed": analysis["pairs_analysed"],
            "pool_pairs": cohort["pool_pairs"],
            "class": analysis["primary_class"],
            "reading": analysis["reading"],
            "margin": tie_margin(),
            "margin_text": [f"{v:.2f}" for v in tie_margin()],
            "C_over_B": ratio_block(ratios["C_over_B"], ("ratio", "ci95", "ci90")),
            "B_over_A": ratio_block(ratios["B_over_A"], ("ratio", "ci95")),
            "C_over_A": ratio_block(ratios["C_over_A"], ("ratio", "ci95")),
        },
        "arms": [{"key": k, "letter": letter, "name": name} for k, letter, name in ARMS],
        "bands": ["5 to 8", "9 to 12", "13 or more"],
        "mazes": {m: maze_walls(m, pins["files"]) for m in MAZES},
        "pairs": pairs,
        "example": example_pair(pairs, ratios["C_over_B"]["ratio"]),
        "provenance": {
            "validation": VALIDATION,
            "validation_sha256": sha256(os.path.join(PKG, VALIDATION)),
            "episodes": EPISODES,
            "episodes_sha256": rec["inputs"][EPISODES],
            "cohort_sha256": rec["inputs"][COHORT],
            "analysis_sha256": rec["inputs"][ANALYSIS],
            "upstream_repo": pins["repo"],
            "upstream_commit": pins["commit"],
        },
    }
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    return data


def main():
    data = build()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, separators=(",", ":"))
    print("wrote", os.path.relpath(OUT, PKG), "pairs", len(data["pairs"]), "example", data["example"])


if __name__ == "__main__":
    main()
