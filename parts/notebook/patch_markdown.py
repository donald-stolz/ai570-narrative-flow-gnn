"""Copy the current markdown cells into the executed notebook without re-running it.
Refuses if any code cell differs from what was executed.  Usage: python parts/notebook/patch_markdown.py"""
import json, subprocess, sys, tempfile
from pathlib import Path
root = Path(__file__).resolve().parents[2]
ex = root / "Donald Stolz-Storm Stokes-Code.ipynb"
with tempfile.TemporaryDirectory() as d:
    fresh = Path(d) / "fresh.ipynb"
    subprocess.run([sys.executable, str(root / "parts/notebook/build_notebook.py"), "--out", str(fresh)], check=True, cwd=root, stdout=subprocess.DEVNULL)
    a, b = json.loads(ex.read_text()), json.loads(fresh.read_text())
assert len(a["cells"]) == len(b["cells"])
n = 0
for x, y in zip(a["cells"], b["cells"]):
    assert x["cell_type"] == y["cell_type"]
    if x["cell_type"] == "code":
        assert "".join(x["source"]) == "".join(y["source"]), "a code cell changed: re-run the notebook instead"
    elif x["source"] != y["source"]:
        x["source"] = y["source"]; n += 1
ex.write_text(json.dumps(a, indent=1))
print("markdown cells updated:", n)
