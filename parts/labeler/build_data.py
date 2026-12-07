"""Build the labeling artifact's data files from data/batch-*/.

Reads   <data>/batch-*/projects.jsonl, manifest.csv, REPORT.md
        <data>/owners.json              {id: {name, nickname}} from scripts/owners_remote.py (optional)
Writes  <site>/data/index.json        one array: batches (report + counts) and record summaries
        <site>/data/batch-NN.K.json   {id: compact project}, a batch split into chunks of at most
                                      CHUNK_BYTES, fetched on demand (each record names its file)

The compact project keeps only what a reader needs (block type, text, nesting, code, alt,
titles, tracks, image paths) and drops ids and timestamps, so the files stay well under
the artifact size limits.  Image paths stay as NextWork gave them (site-relative); the page
turns them into links, since an artifact cannot load images from other sites.  Usage: python build_data.py <data_dir> <site_dir>
"""
import csv
import json
import sys
from pathlib import Path

CHUNK_BYTES = 6_000_000

# Block keys that carry child structure or readable content.
KEEP_SCALARS = ("title", "code", "language", "alt", "level", "placeholder", "src", "tabType",
                "validationType", "optional", "quizId", "label", "name", "listType")


def inline(nodes):
    """Inline nodes -> list of [text, marks] (marks a list of mark types, omitted when none)."""
    out = []
    for n in nodes or []:
        if not isinstance(n, dict):
            continue
        text = n.get("text", "")
        marks = [m.get("type") for m in n.get("marks") or [] if isinstance(m, dict)]
        if n.get("content"):  # nested inline container
            out.extend(inline(n["content"]))
            continue
        out.append([text, marks] if marks else [text])
    return out


def block(b):
    if not isinstance(b, dict):
        return None
    c = {"t": b.get("type") or "?"}
    for k in KEEP_SCALARS:
        v = b.get(k)
        if v not in (None, "", False):
            c[k] = v
    if b.get("content"):
        c["c"] = inline(b["content"])
    if b.get("blocks"):
        c["b"] = blocks(b["blocks"])
    if b.get("items"):
        c["i"] = [item(x) for x in b["items"]]
    if b.get("tabs"):
        c["tabs"] = [{"title": t.get("title") or t.get("label") or t.get("name") or "",
                      "b": blocks(t.get("blocks"))} for t in b["tabs"] if isinstance(t, dict)]
    tr = b.get("tracks")
    if tr and sorted(tr) != ["high", "low", "no"]:
        c["tr"] = tr
    return c


def item(x):
    """List item: inline content, and possibly nested blocks / sub-items."""
    if not isinstance(x, dict):
        return {"c": [[str(x)]]}
    it = {}
    if x.get("content"):
        it["c"] = inline(x["content"])
    if x.get("blocks"):
        it["b"] = blocks(x["blocks"])
    if x.get("items"):
        it["i"] = [item(y) for y in x["items"]]
    return it


def blocks(bs):
    return [c for c in (block(b) for b in bs or []) if c]


def section(s):
    return {"b": blocks(s.get("blocks"))} if isinstance(s, dict) else None


def compact(p):
    out = {"intro": section(p.get("intro")),
           "steps": [{"title": s.get("title") or "", "b": blocks(s.get("blocks"))}
                     for s in p.get("steps") or [] if isinstance(s, dict)]}
    for k in ("secretMission", "missionAccomplished", "beforeYouGo"):
        out[k] = section(p.get(k))
    return out


def words(c):
    """Rough word count of a compact project."""
    n = 0
    stack = [c]
    while stack:
        o = stack.pop()
        if isinstance(o, dict):
            stack.extend(o.values())
        elif isinstance(o, list):
            if o and isinstance(o[0], str):
                n += len(o[0].split())
            else:
                stack.extend(o)
    return n


def main(data_dir, site_dir):
    data_dir, out = Path(data_dir), Path(site_dir) / "data"
    out.mkdir(parents=True, exist_ok=True)
    batches, records, written = [], [], set()
    owners_file = data_dir / "owners.json"
    owners = json.loads(owners_file.read_text()) if owners_file.exists() else {}
    for bdir in sorted(p for p in data_dir.glob("batch-*") if p.is_dir()):
        name = bdir.name
        jl = bdir / "projects.jsonl"
        if not jl.exists():
            continue
        manifest = {}
        if (bdir / "manifest.csv").exists():
            with open(bdir / "manifest.csv", newline="") as f:
                manifest = {row["id"]: row for row in csv.DictReader(f)}
        projects = {}
        with open(jl) as f:
            for line in f:
                if not line.strip():
                    continue
                r = json.loads(line)
                c = compact(r.get("project") or {})
                projects[r["id"]] = c
                m = manifest.get(r["id"], {})
                records.append({
                    "id": r["id"], "batch": name, "file": None, "title": r.get("title", ""),
                    "url": r.get("url", ""), "version": r.get("version", ""),
                    "author_type": r.get("author_type", ""), "era": r.get("era", ""),
                    "group": r.get("group", ""), "label": r.get("label"),
                    "owner": owners.get(r["id"]), "source_kind": m.get("source_kind", ""),
                    "steps": len(c["steps"]), "words": words(c),
                    "manifest": {k: v for k, v in m.items() if v not in ("", None) and k not in ("id", "title")},
                })
        by_id = {rec["id"]: rec for rec in records if rec["batch"] == name}
        chunks, cur, size = [], {}, 0
        for pid, c in projects.items():
            n = len(json.dumps(c, ensure_ascii=False).encode())
            if cur and size + n > CHUNK_BYTES:
                chunks.append(cur)
                cur, size = {}, 0
            cur[pid], size = c, size + n
        if cur:
            chunks.append(cur)
        for k, chunk in enumerate(chunks):
            fname = f"{name}.{k}.json"
            written.add(fname)
            (out / fname).write_text(json.dumps(chunk, ensure_ascii=False, separators=(",", ":")))
            for pid in chunk:
                by_id[pid]["file"] = fname
        report = (bdir / "REPORT.md").read_text() if (bdir / "REPORT.md").exists() else ""
        batches.append({"name": name, "n": len(projects), "report": report})
    # Remove data files from earlier builds that this build did not write.
    for f in out.glob("batch-*.json"):
        if f.name not in written:
            f.unlink()
    (out / "index.json").write_text(json.dumps({"batches": batches, "records": records},
                                               ensure_ascii=False, separators=(",", ":")))
    for f in sorted(out.iterdir()):
        print(f"{f.name:20s} {f.stat().st_size / 1e6:7.2f} MB")
    print(f"{len(batches)} batches, {len(records)} records")


if __name__ == "__main__":
    main(*sys.argv[1:3])
