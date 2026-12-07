"""Parse the video's OUTLINE.md and SCRIPT.md into build/src/slides.json.

slides.json: {"S1": {"title", "time", "status", "bullets": [...], "figure", "notes"}, ...}
Bullets keep the outline's wording; "Figure:" lines are split out. Notes are the script section
for that slide with markdown quote markers, bold and the SWAP headers stripped.
Usage: python parse_video.py OUTLINE.md SCRIPT.md
"""
import json, re, sys
from pathlib import Path

outline, script = (Path(p).read_text() for p in sys.argv[1:3])
slides = {}
cur = None
section = None
for line in outline.splitlines():
    sm = re.match(r"### Section \d+: (.+)", line)
    if sm:
        section = sm[1].strip()
    m = re.match(r"\*\*(S\d+[a-z]?)\. (.+?)\*\* \(([^)]+)\)(?: · (.+))?", line)
    if m:
        cur = slides[m[1]] = {"title": m[2], "time": m[3], "status": (m[4] or "").strip(), "bullets": [], "figure": "", "section": section}
        continue
    if cur is None:
        continue
    if line.startswith("#") or line.startswith("**"):
        cur = None
        continue
    if line.startswith("- "):
        t = line[2:].strip()
        if t.startswith("Figure:"):
            cur["figure"] = t[len("Figure:"):].strip()
        else:
            cur["bullets"].append(t)
    elif line.startswith("  ") and cur["bullets"] and line.strip():
        cur["bullets"][-1] += " " + line.strip()

parts = re.split(r"^## (S\d+[a-z]?)\. .*$", script, flags=re.M)
for sid, body in zip(parts[1::2], parts[2::2]):
    out = []
    for ln in body.strip().splitlines():
        ln = re.sub(r"^>\s?", "", ln)
        if re.match(r"\*\*SWAP", ln):
            continue
        ln = ln.replace("**", "")
        ln = re.sub(r"^\*(.+)\*$", r"[Direction: \1]", ln)
        out.append(ln.rstrip())
    text = re.sub(r"\n{3,}", "\n\n", "\n".join(out)).strip()
    text = re.sub(r"(?<!\n)\n(?!\n)", " ", text)  # unwrap hard-wrapped lines, keep paragraphs
    if sid in slides:
        slides[sid]["notes"] = text

missing = [s for s in slides if not slides[s].get("notes")]
Path(__file__).with_name("src").joinpath("slides.json").write_text(json.dumps(slides, indent=1, ensure_ascii=False))
print(len(slides), "slides; no notes for:", missing or "none")
