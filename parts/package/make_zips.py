"""Build the two submission zips under dist/ and check them.

    python -B parts/package/make_zips.py [--root "<Final Project folder>"] [--check]

Refuses (exit 1, message on stderr) when a file is missing, when the notebook has an unexecuted or
error code cell, when its outputs contain "SMOKE RUN", or when LABELS.md still has [PENDING].
--check only unzips both existing zips into one temp folder and verifies the layout.
"""
import argparse, json, sys, tempfile, zipfile
from pathlib import Path

AUTHORS = "Donald Stolz-Storm Stokes"
NOTEBOOK = f"{AUTHORS}-Code.ipynb"
CODE_FILES = [NOTEBOOK, "narrative_flow_gnn.keras", "narrative_flow_gnn_config.json", "requirements.txt"]
DATA_FILES = ["data/projects.jsonl", "data/embeddings.npz", "data/LABELS.md"]
CODE_ZIP, DATA_ZIP = f"{AUTHORS}-Code.zip", f"{AUTHORS}-dataset.zip"


def fail(msg):
    sys.exit(f"make_zips: {msg}")


def check_notebook(path):
    nb = json.loads(path.read_text(encoding="utf-8"))
    for n, cell in enumerate(nb["cells"]):
        if cell["cell_type"] != "code":
            continue
        if cell.get("execution_count") is None:
            fail(f"{path.name}: code cell {n} was not executed")
        for out in cell.get("outputs", []):
            if out.get("output_type") == "error":
                fail(f"{path.name}: code cell {n} has an error output ({out.get('ename')})")
            text = "".join(out.get("text", [])) + json.dumps(out.get("data", {}))
            if "SMOKE RUN" in text:
                fail(f"{path.name}: code cell {n} output contains 'SMOKE RUN' (smoke fixture, not real data)")


def build(root):
    src = {name: root / name for name in CODE_FILES}
    src["requirements.txt"] = root / "parts" / "notebook" / "requirements.txt"
    src.update({name: root / name for name in DATA_FILES})
    missing = [str(p.relative_to(root)) for p in src.values() if not p.is_file()]
    if missing:
        fail("missing file(s): " + ", ".join(missing))
    check_notebook(src[NOTEBOOK])
    if "[PENDING" in src["data/LABELS.md"].read_text(encoding="utf-8"):
        fail("data/LABELS.md still contains [PENDING]")
    dist = root / "dist"
    dist.mkdir(exist_ok=True)
    for zname, names in ((CODE_ZIP, CODE_FILES), (DATA_ZIP, DATA_FILES)):
        with zipfile.ZipFile(dist / zname, "w", zipfile.ZIP_DEFLATED) as z:
            for name in names:
                z.write(src[name], name)
        print("wrote", dist / zname)


def check(root):
    with tempfile.TemporaryDirectory() as tmp:
        for zname in (CODE_ZIP, DATA_ZIP):
            zpath = root / "dist" / zname
            if not zpath.is_file():
                fail(f"missing {zpath}")
            with zipfile.ZipFile(zpath) as z:
                if z.testzip() is not None:
                    fail(f"{zname} is corrupt")
                z.extractall(tmp)
        out = Path(tmp)
        bad = [n for n in CODE_FILES + DATA_FILES if not (out / n).is_file()]
        if bad:
            fail("after unzipping both zips into one folder, missing: " + ", ".join(bad))
        extra = sorted(str(p.relative_to(out)) for p in out.rglob("*") if p.is_file()
                       and str(p.relative_to(out)) not in CODE_FILES + DATA_FILES)
        if extra:
            fail("unexpected file(s) in the zips: " + ", ".join(extra))
        check_notebook(out / NOTEBOOK)
    print("check ok: unzipping both zips into one folder gives", ", ".join(CODE_FILES + DATA_FILES))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--root", default=str(Path(__file__).resolve().parents[2]))
    ap.add_argument("--check", action="store_true", help="verify existing dist/ zips instead of building")
    a = ap.parse_args()
    (check if a.check else build)(Path(a.root))
