"""Apply Don's exported labels to the records, as label source "don-review".

    python labels_merge.py LABELS.json data/batch-*/projects.jsonl [--dry-run]

LABELS.json is the labeling page's export: [{"id", "grade", "note", "labeled_at"}, ...].
Each record whose id is in it gets
    label = {"grade": <A-D>, "source": "don-review",
             "evidence": "Don review <labeled_at>: <note> | previous label: <grade> (<source>): <evidence>"}
The previous label is kept inside the evidence text. Re-running with the same export changes
nothing (a record already carrying that review, same labeled_at, is skipped). A newer review
of the same project replaces the older one, and the older review becomes the "previous label".

Files are rewritten in place, atomically. Note: scripts/sync-labeler.sh recopies data/ from
nw-mbp, which overwrites these files, so run this merge again after every sync.
"""
import argparse
import json
import os
import sys
import tempfile

GRADES = ["A", "B", "C", "D"]


def load_labels(path):
    with open(path) as f:
        rows = json.load(f)
    if not isinstance(rows, list):
        sys.exit(f"{path}: expected a JSON array of {{id, grade, note, labeled_at}}")
    labels = {}
    for i, r in enumerate(rows):
        if not isinstance(r, dict) or not isinstance(r.get("id"), str) or r.get("grade") not in GRADES \
                or not isinstance(r.get("labeled_at"), str):
            sys.exit(f"{path}: entry {i} is not a valid label: {r!r}")
        prev = labels.get(r["id"])
        if prev is None or r["labeled_at"] > prev["labeled_at"]:
            labels[r["id"]] = r
    return labels


def stamp(review):
    return f"Don review {review['labeled_at']}"


def merged_label(old, review):
    note = (review.get("note") or "").strip()
    evidence = stamp(review) + (f": {note}" if note else "")
    if old:
        evidence += (f" | previous label: {old.get('grade') or 'none'} ({old.get('source') or '?'})"
                     f": {old.get('evidence') or ''}")
    else:
        evidence += " | previous label: none"
    return {"grade": review["grade"], "source": "don-review", "evidence": evidence}


def merge_file(path, labels, dry_run):
    changed = skipped = 0
    seen = set()
    lines = []
    with open(path) as f:
        for line in f:
            if not line.strip():
                continue
            rec = json.loads(line)
            review = labels.get(rec.get("id"))
            if review is not None:
                seen.add(rec["id"])
                old = rec.get("label")
                if old and old.get("source") == "don-review" and (old.get("evidence") or "").startswith(stamp(review)):
                    skipped += 1
                else:
                    rec["label"] = merged_label(old, review)
                    changed += 1
                    line = json.dumps(rec, ensure_ascii=False) + "\n"
            lines.append(line if line.endswith("\n") else line + "\n")
    if changed and not dry_run:
        fd, tmp = tempfile.mkstemp(dir=os.path.dirname(path) or ".", suffix=".tmp")
        with os.fdopen(fd, "w") as f:
            f.writelines(lines)
        os.replace(tmp, path)
    return changed, skipped, seen


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("labels")
    ap.add_argument("records", nargs="+", help="projects.jsonl files")
    ap.add_argument("--dry-run", action="store_true", help="report, write nothing")
    a = ap.parse_args()
    labels = load_labels(a.labels)
    seen_all = set()
    for path in a.records:
        changed, skipped, seen = merge_file(path, labels, a.dry_run)
        seen_all |= seen
        print(f"{path}: {changed} relabeled, {skipped} already merged")
    missing = sorted(set(labels) - seen_all)
    print(f"{len(labels)} labels in export, {len(seen_all)} matched"
          + (" (dry run, nothing written)" if a.dry_run else ""))
    if missing:
        print(f"{len(missing)} ids not found in the given files: {', '.join(missing[:10])}"
              + (" ..." if len(missing) > 10 else ""))


if __name__ == "__main__":
    main()
