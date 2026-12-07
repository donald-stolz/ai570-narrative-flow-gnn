"""Merge the pulled batches into the one dataset file the notebook reads.

    python3 -I scripts/build_dataset.py        (from the Final Project folder)

Reads data/batch-*/projects.jsonl (labels already merged by parts/labels-merge/labels_merge.py) and
data/owners.json, writes data/projects.jsonl. Community projects get group "owner:<n>" (a number per
owner, no names), so all projects by one community author stay on one side of every split. A record's
own group (shared-outline generator runs) is kept. Ids must be unique.
"""
import glob, json, collections
from pathlib import Path

root = Path(__file__).resolve().parents[1]
owners = json.loads((root / "data/owners.json").read_text())
owner_no, out, seen = {}, [], set()
for f in sorted(glob.glob(str(root / "data/batch-*/projects.jsonl"))):
    for line in open(f, encoding="utf-8"):
        r = json.loads(line)
        assert r["id"] not in seen, r["id"]
        seen.add(r["id"])
        o = owners.get(r["id"])
        if r["author_type"] == "community" and not r.get("group") and o:
            r["group"] = f"owner:{owner_no.setdefault(o['nickname'], len(owner_no) + 1)}"
        out.append(r)
(root / "data/projects.jsonl").write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in out), encoding="utf-8")
lab = collections.Counter((r["label"] or {}).get("grade", "unlabeled") for r in out)
print(len(out), "records;", dict(sorted(lab.items())), "; community owner groups:", len(owner_no),
      "; community without owner:", sum(r["author_type"] == "community" and not r.get("group") for r in out))
