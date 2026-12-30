import json
from pathlib import Path

from website.build.check_projection import wall_projection_sha256


ROOT = Path(__file__).resolve().parents[1]


def test_saved_maze_walls_match_projection_pins():
    data = json.loads((ROOT / "website/public/data.json").read_text())
    pins = json.loads((ROOT / "website/build/maze-projection-pins.json").read_text())

    assert set(data["mazes"]) == set(pins["wall_projection_sha256"])
    for maze, walls in data["mazes"].items():
        assert wall_projection_sha256(walls) == pins["wall_projection_sha256"][maze]


def test_public_projection_hash_changes_when_a_wall_changes():
    data = json.loads((ROOT / "website/public/data.json").read_text())
    pins = json.loads((ROOT / "website/build/maze-projection-pins.json").read_text())
    maze = "0000"
    walls = data["mazes"][maze]
    before = wall_projection_sha256(walls)
    changed = json.loads(json.dumps(walls))
    row = list(changed["p1"]["v"][0])
    row[0] = "1" if row[0] == "0" else "0"
    changed["p1"]["v"][0] = "".join(row)

    assert before == pins["wall_projection_sha256"][maze]
    assert wall_projection_sha256(changed) != pins["wall_projection_sha256"][maze]
