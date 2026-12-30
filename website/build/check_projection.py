"""Compare every field in dist/data.json and every claim-bearing sentence and number in dist/*.html back to its source.

Recomputes from the raw files with its own parsing (it does not call project_data.py). Exit 1 on any difference.
"""
import hashlib
import html
import json
import math
import os
import re
import sys
from html.parser import HTMLParser

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DIST = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "dist"))
ALLOW = os.path.join(os.path.dirname(__file__), "..", "claims-allow.txt")
NUMBER = re.compile(r"(?<![\w.#-])(\d{1,3}(?:,\d{3})+|\d+)(?:\.(\d+))?(%)?(?![\w-])")
problems = []


def fail(msg):
    problems.append(msg)


def sha(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def wall_projection_sha256(walls):
    projection = {side: walls[side] for side in ("p1", "p2")}
    packed = json.dumps(projection, sort_keys=True, separators=(",", ":")).encode()
    return hashlib.sha256(packed).hexdigest()


def src(rel):
    with open(os.path.join(PKG, rel)) as f:
        return json.load(f)


def tokens(text):
    return {f"{m.group(1).replace(',', '')}.{m.group(2)}" if m.group(2) else m.group(1).replace(",", "") for m in NUMBER.finditer(text)}


class ClaimText(HTMLParser):
    """Collects the text of every element carrying data-claim, and every href and src."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack, self.found, self.links, self.ids = [], [], [], set()

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if "id" in a:
            self.ids.add(a["id"])
        for key in ("href", "src"):
            if a.get(key):
                self.links.append(a[key])
        if tag in ("br", "img", "input", "meta", "link", "hr", "source", "path", "rect", "circle", "line"):
            return
        self.stack.append([tag, a.get("data-claim"), []])

    def handle_endtag(self, tag):
        while self.stack:
            t, claim, parts = self.stack.pop()
            if claim:
                self.found.append((claim, " ".join("".join(parts).split())))
            if self.stack:
                self.stack[-1][2].extend(parts)
            if t == tag:
                break

    def handle_data(self, data):
        if self.stack:
            self.stack[-1][2].append(data)


def check_data(data, claims, public=False):
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        fail("data_sha256 does not match the data body")
    src_claims = [{k: c[k] for k in ("id", "text", "display_values", "label")} for c in claims]
    if data["claims"] != src_claims:
        fail("claims in data.json differ from claims.json")
    shown = {v for c in claims for v in c["display_values"]}

    analysis = src("results/extension/analysis-run-1.json")
    cohort = src("results/eval-cohort.json")
    res = data["result"]
    for key, want in (("pairs_analysed", analysis["pairs_analysed"]), ("pool_pairs", cohort["pool_pairs"]),
                      ("class", analysis["primary_class"]), ("reading", analysis["reading"])):
        if res[key] != want:
            fail(f"result.{key} {res[key]!r} != {want!r}")
    for name, keys in (("C_over_B", ("ratio", "ci95", "ci90")), ("B_over_A", ("ratio", "ci95")), ("C_over_A", ("ratio", "ci95"))):
        for k in keys:
            raw = analysis["ratios"][name][k]
            vals = raw if isinstance(raw, list) else [raw]
            got = res[name][k] if isinstance(res[name][k], list) else [res[name][k]]
            text = res[name]["text"][k] if isinstance(res[name]["text"][k], list) else [res[name]["text"][k]]
            for v, g, t in zip(vals, got, text):
                if abs(v - g) > 0.0005 or f"{v:.3f}" != t:
                    fail(f"result.{name}.{k}: {g} / {t} does not round {v}")
                if t not in shown:
                    fail(f"result.{name}.{k}: {t} is not in any claim's display_values")
    with open(os.path.join(PKG, "src", "coordexp", "analysis.py")) as f:
        m = re.search(r"^MARGIN = \(([\d.]+), ([\d.]+)\)", f.read(), re.M)
    if not m or res["margin"] != [float(m.group(1)), float(m.group(2))]:
        fail("result.margin differs from MARGIN in src/coordexp/analysis.py")
    for t in res["margin_text"]:
        if t not in shown:
            fail(f"margin text {t} is not in any claim's display_values")

    episodes = {}
    with open(os.path.join(PKG, "results/extension/run-1/episodes.jsonl")) as f:
        for line in f:
            e = json.loads(line)
            episodes[(e["index"], e["arm"])] = e
    order = cohort["order"]
    if [p["i"] for p in data["pairs"]] != [r["index"] for r in order]:
        fail("pair order differs from the sealed play order")
    for p, r in zip(data["pairs"], order):
        for k_data, k_src in (("maze", "maze"), ("start", "start"), ("goal", "goal"), ("band", "band"), ("oracle", "oracle"), ("seed", "seed")):
            if p[k_data] != r[k_src]:
                fail(f"pair {p['i']}: {k_data} differs from the cohort")
        if set(p["arms"]) != {"none", "discounted", "self_plan"}:
            fail(f"pair {p['i']}: arms {sorted(p['arms'])}")
        for arm, rec in p["arms"].items():
            e = episodes.get((p["i"], arm))
            if not e or {k: e[k] for k in ("steps", "switches", "success")} != rec or e["seed"] != p["seed"]:
                fail(f"pair {p['i']} {arm}: differs from episodes.jsonl")
    if len(data["pairs"]) != len(episodes) // 3:
        fail("pair count differs from the episode file")

    upstream = src("environment/upstream-inputs.json")
    projection_pins = src("website/build/maze-projection-pins.json")
    pins = upstream["files"]
    if data["provenance"]["upstream_commit"] != projection_pins["upstream_commit"]:
        fail("maze wall projection pins name a different upstream commit")
    for maze, walls in data["mazes"].items():
        rel = f"src/mhri/envs/maze_layouts/{maze}.json"
        if walls["sha256"] != pins[rel]:
            fail(f"maze {maze}: layout hash differs from its pin")
        wall_pin = projection_pins["wall_projection_sha256"].get(maze)
        if not wall_pin or wall_projection_sha256(walls) != wall_pin:
            fail(f"maze {maze}: saved wall arrays differ from the pinned projection")
        if public:
            for side in ("p1", "p2"):
                v, h = walls[side]["v"], walls[side]["h"]
                if len(v) != 9 or any(len(row) != 8 or set(row) - {"0", "1"} for row in v):
                    fail(f"maze {maze} {side}: vertical wall shape is invalid")
                if len(h) != 8 or any(len(row) != 9 or set(row) - {"0", "1"} for row in h):
                    fail(f"maze {maze} {side}: horizontal wall shape is invalid")
            continue
        path = os.path.join(PKG, "private", "src-clone", "mhri_intent", rel)
        if sha(path) != pins[rel]:
            fail(f"maze {maze}: upstream layout differs from its pin")
        with open(path) as f:
            layout = json.load(f)
        for side, key in (("p1", "p1-walls"), ("p2", "p2-walls")):
            want_v = {(w["from"]["y"], w["from"]["x"]) for w in layout[key] if w["from"]["y"] == w["to"]["y"]}
            want_h = {(w["from"]["y"], w["from"]["x"]) for w in layout[key] if w["from"]["y"] != w["to"]["y"]}
            got_v = {(r, c) for r, row in enumerate(walls[side]["v"]) for c, ch in enumerate(row) if ch == "1"}
            got_h = {(r, c) for r, row in enumerate(walls[side]["h"]) for c, ch in enumerate(row) if ch == "1"}
            if got_v != want_v or got_h != want_h:
                fail(f"maze {maze} {side}: walls differ from the layout")

    target = math.log(analysis["ratios"]["C_over_B"]["ratio"])
    cands = [(abs(math.log(e_c["steps"] / e_b["steps"]) - target), i) for (i, arm), e_b in episodes.items() if arm == "discounted"
             for e_c in [episodes[(i, "self_plan")]] if e_c["steps"] != e_b["steps"]]
    cands.sort(key=lambda t: (t[0], [r["index"] for r in order].index(t[1])))
    if data["example"] != cands[0][1]:
        fail(f"example pair {data['example']} is not the rule's pick {cands[0][1]}")

    prov = data["provenance"]
    val = src(prov["validation"])
    if not val["passed"] or sha(os.path.join(PKG, prov["validation"])) != prov["validation_sha256"]:
        fail("validation record changed or did not pass")
    for key, rel in (("episodes_sha256", "results/extension/run-1/episodes.jsonl"), ("cohort_sha256", "results/eval-cohort.json"),
                     ("analysis_sha256", "results/extension/analysis-run-1.json")):
        if sha(os.path.join(PKG, rel)) != prov[key] or val["inputs"].get(rel) != prov[key]:
            fail(f"provenance {key} differs from the file or the validation inputs")


def check_pages(claims):
    by_id = {c["id"]: " ".join(c["text"].split()) for c in claims}
    backed = set().union(*(tokens(str(v)) for c in claims for v in c["display_values"]))
    allowed = set()
    if os.path.exists(ALLOW):
        allowed = {line.split("#")[0].strip() for line in open(ALLOW) if line.split("#")[0].strip()}
    tagged = 0
    for name in sorted(os.listdir(DIST)):
        if not name.endswith(".html"):
            continue
        raw = open(os.path.join(DIST, name), encoding="utf-8").read()
        parser = ClaimText()
        parser.feed(raw)
        for cid, text in parser.found:
            tagged += 1
            if by_id.get(cid) != html.unescape(text):
                fail(f"{name}: sentence tagged {cid} differs from claims.json: {text[:80]}")
        visible = re.sub(r"(?is)<(script|style|svg)\b.*?</\1>|<!--.*?-->", " ", raw)
        visible = html.unescape(re.sub(r"<[^>]+>", " ", visible))
        for tok in sorted(tokens(visible) - backed - allowed):
            fail(f"{name}: number {tok} is not in claims.json display_values or claims-allow.txt")
        for link in parser.links:
            if link.startswith(("http://", "https://", "mailto:", "data:")):
                continue
            if link.startswith("#"):
                if link[1:] and link[1:] not in parser.ids:
                    fail(f"{name}: anchor {link} has no target")
                continue
            clean = link.split("#")[0].split("?")[0]
            base = os.environ.get("SITE_BASE", "./")
            if clean.startswith("/") and base.startswith("/") and clean.startswith(base):
                clean = clean[len(base):]
            target = os.path.normpath(os.path.join(DIST, clean.lstrip("/")))
            if clean in ("", "/", "./", "."):
                target = os.path.join(DIST, "index.html")
            if not os.path.exists(target):
                fail(f"{name}: link {link} does not resolve in dist/ under SITE_BASE={base}")
    return tagged


def main():
    public = "--public" in sys.argv[1:]
    claims = src("claims.json")["claims"]
    with open(os.path.join(DIST, "data.json")) as f:
        check_data(json.load(f), claims, public=public)
    tagged = check_pages(claims)
    for p in problems:
        print("FAIL", p)
    mode = "public projection" if public else "full projection"
    print(f"{mode} check {'FAIL' if problems else 'PASS'} ({tagged} tagged sentences, {len(problems)} problems)")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
