"""Assemble the AI 570 final-project notebook from the parts, in the course template's section order.

Usage (from the Final Project folder):
    python parts/notebook/build_notebook.py [--out "Donald Stolz-Storm Stokes-Code.ipynb"]

Each parts/ module is pasted whole into one code cell, because the grader opens a single file.
The notebook reads data/projects.jsonl and data/embeddings.npz (the dataset zip's data/ folder) and raises
FileNotFoundError naming that path, with a pointer to Readme.txt, when the file is missing. Only with the
environment variable NARRATIVE_FLOW_SMOKE=1 does it run on the smoke fixture
(parts/data/smoke_projects.jsonl, random labels), and it says so in a banner at the top.
"""
import argparse
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]          # .../Final Project
PARTS = ROOT / "parts"
MD_DIR = Path(__file__).resolve().parent / "md"


def module_source(rel):
    src = (PARTS / rel).read_text()
    # Drop the module's own `if __name__ == "__main__":` block, if any: it is test/CLI code.
    src = re.split(r"\nif __name__ == [\"']__main__[\"']:", src)[0].rstrip() + "\n"
    return f"# ---- {rel} (pasted from parts/; see Credits) ----\n" + src


def md(name):
    return (MD_DIR / f"{name}.md").read_text().strip() + "\n"


def code(name):
    return (MD_DIR / f"{name}.py").read_text().strip() + "\n"


def cells():
    out = []
    M = lambda s: out.append(("markdown", s))
    C = lambda s: out.append(("code", s))

    M(md("00_title"))
    M(md("01_team"))
    M(md("02_problem"))
    M(md("03_data_collection"))
    M(md("04_packages"))
    C(code("04_packages"))
    M(md("05_preprocessing"))
    C(module_source("data/graphs.py"))
    C(module_source("eval/metrics.py"))
    C(code("05_load"))
    M(md("05_load_interp"))
    C(code("05_explore"))
    M(md("05_explore_interp"))
    M(md("06_methodology"))
    M(md("07_fitting"))
    C(module_source("baselines/baselines.py"))
    C(module_source("gnn/gnn.py"))
    C(code("07_split"))
    M(md("07_split_interp"))
    C(code("07_train_helpers"))
    C(code("07_cv"))
    M(md("07_cv_interp"))
    C(code("07_final_fit"))
    M(md("08_evaluation"))
    C(code("08_test_table"))
    M(md("08_test_interp"))
    C(code("08_confusion"))
    C(code("08_by_source"))
    C(code("08_binary"))
    M(md("08_binary_interp"))
    C(code("08_ablation"))
    M(md("08_ablation_interp"))
    C(code("08_save_reload"))
    M(md("09_demo"))
    C(code("09_demo"))
    M(md("09_demo_interp"))
    M(md("10_issues"))
    M(md("11_references"))
    M(md("12_credits"))
    C("# End of Project\n")
    return out


def to_nb(cell_list):
    nb_cells = []
    for kind, src in cell_list:
        lines = src.splitlines(keepends=True)
        if kind == "markdown":
            nb_cells.append({"cell_type": "markdown", "metadata": {}, "source": lines})
        else:
            nb_cells.append({"cell_type": "code", "metadata": {}, "execution_count": None,
                             "outputs": [], "source": lines})
    return {
        "cells": nb_cells,
        "metadata": {
            "kernelspec": {"display_name": "Python 3 (ipykernel)", "language": "python", "name": "python3"},
            "language_info": {"name": "python"},
        },
        "nbformat": 4,
        "nbformat_minor": 5,
    }


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(ROOT / "Donald Stolz-Storm Stokes-Code.ipynb"))
    args = ap.parse_args()
    nb = to_nb(cells())
    Path(args.out).write_text(json.dumps(nb, indent=1, ensure_ascii=False) + "\n")
    print(f"wrote {args.out}: {len(nb['cells'])} cells")
