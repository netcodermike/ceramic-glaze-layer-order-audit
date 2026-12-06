"""Exercise the documented CLI with a real fixture and targeted edge cases."""

import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parent


def invoke(path):
    return subprocess.run([sys.executable, "-X", "utf8", "app.py", str(path), "--json"], cwd=ROOT,
                          text=True, capture_output=True, encoding="utf-8", timeout=15)


def rejects(payload):
    with TemporaryDirectory() as temporary:
        path = Path(temporary) / "bad.json"
        path.write_text(json.dumps(payload), encoding="utf-8")
        result = invoke(path)
        assert result.returncode == 2 and "error:" in result.stderr.lower(), result


sample = invoke("sample.json")
assert sample.returncode == 0, sample.stderr
report = json.loads(sample.stdout)
rejects([])

from core import analyze

pieces = {row["id"]: row for row in report["pieces"]}
assert pieces["Tile-07"]["exact"]
assert pieces["Tile-12"]["missing"] == {"Mist": 1} and pieces["Tile-12"]["order_displaced"] == 0
assert pieces["Tile-14"]["extra"] == {"Stamp": 1} and pieces["Tile-14"]["order_displaced"] == 1
assert pieces["Tile-19"]["order_displaced"] == 2
assert analyze({"plan": [], "pieces": [{"id": "Empty", "layers": []}]})["pieces"][0]["exact"]
rejects({"plan": [""], "pieces": []})
rejects({"plan": ["a"], "pieces": [{"id": "x", "layers": []}, {"id": "x", "layers": []}]})

print("Synthetic sample and edge cases passed.")
