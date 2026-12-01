"""Check a case packet downloaded from the site against the raw episode file and the built data.

Usage: python3 tools/check_export.py <packet.json> [--data website/dist/data.json]
       python3 tools/check_export.py <packet.json> --selftest   (planted corruptions must each be rejected)
Exit 0 when every check passes, 1 otherwise. Run from the package folder.
"""
import copy
import hashlib
import json
import os
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
EPISODES = "results/extension/run-1/episodes.jsonl"
VALIDATION = "results/extension-run-1-validation.json"
ARMS = {"none", "discounted", "self_plan"}


def sha_file(rel):
    with open(os.path.join(PKG, rel), "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def data_path(argv):
    if "--data" in argv:
        return argv[argv.index("--data") + 1]
    for rel in ("website/dist/data.json", "website/public/data.json"):
        if os.path.exists(os.path.join(PKG, rel)):
            return os.path.join(PKG, rel)
    raise SystemExit("FAIL no website/dist/data.json or website/public/data.json; build the site first")


def check(packet, data):
    problems = []
    need = ("schema", "package_version", "data_sha256", "claim_ids", "exported_at", "kind", "mode", "pair", "episodes", "sources")
    missing = [k for k in need if k not in packet]
    if missing:
        return [f"missing fields: {', '.join(missing)}"]
    if packet["schema"] != 1 or packet["kind"] != "case packet":
        problems.append("schema or kind is not a version 1 case packet")
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        problems.append("the site data does not hash to its own data_sha256")
    if packet["data_sha256"] != data["data_sha256"] or packet["package_version"] != data["package_version"]:
        problems.append("data_sha256 or package_version differs from the site data")
    with open(os.path.join(PKG, "claims.json")) as f:
        ids = {c["id"] for c in json.load(f)["claims"]}
    if not packet["claim_ids"] or not set(packet["claim_ids"]) <= ids:
        problems.append(f"claim ids {packet['claim_ids']} are not all in claims.json")
    with open(os.path.join(PKG, VALIDATION)) as f:
        validation = json.load(f)
    actual = sha_file(EPISODES)
    if not validation.get("passed") or validation["inputs"].get(EPISODES) != actual:
        problems.append("the episode file is not the one the passed validation covered")
    if packet["sources"].get("episodes") != EPISODES or packet["sources"].get("episodes_sha256") != actual:
        problems.append("packet names a different episode file or hash")
    episodes = {}
    with open(os.path.join(PKG, EPISODES)) as f:
        for line in f:
            e = json.loads(line)
            episodes[(e["index"], e["arm"])] = e
    pair = packet["pair"]
    with open(os.path.join(PKG, "results/eval-cohort.json")) as f:
        row = next((r for r in json.load(f)["order"] if r["index"] == pair.get("index")), None)
    if row is None:
        return problems + [f"pair {pair.get('index')} is not in the evaluation cohort"]
    for key in ("maze", "start", "goal", "band", "oracle", "seed"):
        if pair.get(key) != row[key]:
            problems.append(f"pair.{key} {pair.get(key)!r} differs from the cohort ({row[key]!r})")
    arms = [e.get("arm") for e in packet["episodes"]]
    if sorted(arms) != sorted(ARMS):
        problems.append(f"episodes must hold each arm once, found {arms}")
    for ep in packet["episodes"]:
        raw = episodes.get((pair.get("index"), ep.get("arm")))
        if raw is None:
            continue
        for key in ("steps", "switches", "success", "seed"):
            if ep.get(key, raw["seed"] if key == "seed" else None) != raw[key]:
                problems.append(f"{ep.get('arm')}.{key} {ep.get(key)!r} differs from the episode file ({raw[key]!r})")
    maze_sha = data["mazes"].get(pair.get("maze"), {}).get("sha256")
    if packet["sources"].get("maze_layout_sha256") != maze_sha:
        problems.append("maze layout hash differs from the site data")
    return problems


def selftest(packet, data):
    cases = {
        "one step count raised by 1": lambda p: p["episodes"][0].__setitem__("steps", p["episodes"][0]["steps"] + 1),
        "arms swapped between two episodes": lambda p: (p["episodes"][1].__setitem__("arm", p["episodes"][2]["arm"])),
        "episode hash edited": lambda p: p["sources"].__setitem__("episodes_sha256", "0" * 64),
        "data hash edited": lambda p: p.__setitem__("data_sha256", "f" * 64),
        "unknown claim id": lambda p: p.__setitem__("claim_ids", ["C99"]),
        "pair moved to another start": lambda p: p["pair"].__setitem__("start", [p["pair"]["start"][0], (p["pair"]["start"][1] + 1) % 9]),
    }
    ok = not check(packet, data)
    print(("ok  " if ok else "FAIL"), "the untouched packet passes")
    for name, corrupt in cases.items():
        bad = copy.deepcopy(packet)
        corrupt(bad)
        rejected = bool(check(bad, data))
        ok &= rejected
        print(("ok  " if rejected else "FAIL"), f"rejects: {name}")
    return ok


def main(argv):
    if len(argv) < 2:
        raise SystemExit(__doc__)
    with open(argv[1]) as f:
        packet = json.load(f)
    with open(data_path(argv)) as f:
        data = json.load(f)
    if "--selftest" in argv:
        ok = selftest(packet, data)
        print("selftest", "PASS" if ok else "FAIL")
        return 0 if ok else 1
    problems = check(packet, data)
    for p in problems:
        print("FAIL", p)
    if not problems:
        print(f"PASS case packet for pair {packet['pair']['index']}: {len(packet['episodes'])} episodes match {EPISODES} and the site data {packet['data_sha256'][:12]}")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
