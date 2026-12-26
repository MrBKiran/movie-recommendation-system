"""The web page in docs/ must give the same answers as the Python code. Needs Node; skipped without it."""
import json
import shutil
import subprocess
from pathlib import Path

import pytest

from rec.catalog import fictional
from rec.export import site_data, site_model
from rec.serve import recommend

ROOT = Path(__file__).parents[1]
pytestmark = pytest.mark.skipif(not shutil.which("node"), reason="Node is not installed")


def js(expression, data):
    code = ("const M=require('./docs/model.js');const d=JSON.parse(require('fs').readFileSync(0,'utf8'));"
            f"console.log(JSON.stringify({expression}))")
    out = subprocess.run(["node", "-e", code], input=json.dumps(data), capture_output=True, text=True,
                         check=True, cwd=ROOT)
    return json.loads(out.stdout)


@pytest.mark.parametrize("liked,seen,genres", [([], [], []), ([], [], ["Comedy"]), ([1, 5, 9], [13], []),
                                               ([2], [], ["Comedy", "Drama"]), (list(range(1, 25)), [], [])])
def test_browser_list_matches_python(liked, seen, genres):
    model = site_model(*fictional())
    index = {m: i for i, m in enumerate(model.items)}
    liked = [m for m in liked if m in index]
    seen = set(seen) | set(liked)
    want = recommend(model, seen, liked, genres=genres or None)
    got = js("M.recommend(d.m, new Set(d.seen), d.liked, d.genres)",
             {"m": site_data(model), "seen": [index[m] for m in seen if m in index],
              "liked": [index[m] for m in liked], "genres": genres})
    assert [model.items[p["i"]] for p in got] == [r["movieId"] for r in want]
    assert [p["why"] for p in got] == [r["why"] for r in want]
