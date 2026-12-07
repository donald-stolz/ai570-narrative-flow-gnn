"""Print {project id: {"name", "nickname"}} for every Project meta.json the pulls kept on nw-mbp.

Runs on nw-mbp, fed over ssh by scripts/sync-labeler.sh:
    ssh nw-mbp python3 - < scripts/owners_remote.py > data/owners.json
The records in data/batch-*/projects.jsonl do not carry the owner; the data pull left it in
each Project's API metadata (meta.json) in _work/ (API pulls) and in nw-project-writers
(repo pulls and generator runs; generator runs have no owner).  Read-only.
"""
import glob
import json
import os
import sys

HOME = os.path.expanduser("~")
PATTERNS = (f"{HOME}/ai570-export/_work/*/*/meta.json",
            f"{HOME}/nw-project-writers/projects/*/pulls/*/meta.json",
            f"{HOME}/nw-project-writers/projects/*/runs/*/meta.json")

owners = {}
for pattern in PATTERNS:
    for path in sorted(glob.glob(pattern)):
        try:
            with open(path) as f:
                meta = json.load(f)
        except (OSError, ValueError):
            continue
        owner = meta.get("owner") if isinstance(meta, dict) else None
        if meta.get("id") and isinstance(owner, dict) and owner.get("nickname"):
            owners.setdefault(meta["id"], {"name": owner.get("name") or "", "nickname": owner["nickname"]})
json.dump(owners, sys.stdout, ensure_ascii=False, sort_keys=True, indent=0)
sys.stdout.write("\n")
