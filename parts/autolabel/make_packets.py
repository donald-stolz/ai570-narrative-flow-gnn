"""Render projects to plain text for agent graders, with no provenance fields.

  python make_packets.py <out dir> [--agents 7] [--families claude,gemini] [--only ids.txt] [--rubric RUBRIC-v2.md] # anchors + held-out human check set + grader briefs
Writes <out>/texts/<id>.txt, <out>/anchors.json (id, grade), <out>/ids.txt (to grade),
<out>/truth.json (id -> human grade, source). Graders must not be shown truth.json.
"""
import argparse, glob, json, os, random, re, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "data"))
from graphs import parse_project

ROOT = os.path.join(os.path.dirname(__file__), "..", "..")
ANCHORS = ["Clean and Analyze Excel Data with Claude", "Edit Videos with AI",
           "Build a Rail-Crossing Safety Sandbox", "Build an Ubuntu Sovereign Dock",
           "Build Inbox Reply Radar with Gemini", "Build a Focus Island with Vorssaint",
           # D examples added 2026-12-06 (Don): graders gave almost no D with one D example.
           "Manage AlmaLinux with Foreman", "Linux & Terminal Mastery", "Fraud Detection Decision Lab"]
# Grader briefs report to the terminal that builds the packets.
REPORT_TO = os.environ.get("HC_TERMINAL_ID", "t2q")
HUMAN = ("don-review", "human-blind-grade")
# Source tells in the body text. Graders get the title and section text only (no author, owner, url,
# era or label fields); these two masks remove what the text itself gives away.
OWNERS = json.load(open(os.path.join(ROOT, "data", "owners.json")))
BRAND = re.compile(r"nextwork", re.I)


def records():
    for p in sorted(glob.glob(os.path.join(ROOT, "data", "batch-*", "projects.jsonl"))):
        for line in open(p):
            yield json.loads(line)


def render(rec):
    parts = [f"# {rec['title']}"]
    for s in parse_project(rec["project"]):
        parts.append(f"\n## {s['name']}\n{s['text']}")
    text = "\n".join(parts) + "\n"
    name = (OWNERS.get(rec["id"]) or {}).get("name") or ""
    if " " in name.strip():  # full names only: one-word names and nicknames match ordinary words
        text = re.sub(r"(?<!\w)" + re.escape(name.strip()) + r"(?!\w)", "the author", text, flags=re.I)
    return BRAND.sub(lambda m: "EXAMPLE" if m.group(0).isupper() else "Example" if m.group(0)[0].isupper() else "example", text)


def main(out, n=7, families=("claude", "gemini"), only=None, rubric="RUBRIC.md"):
    os.makedirs(os.path.join(out, "texts"), exist_ok=True)
    anchors, ids, truth = [], [], {}
    for r in records():
        lab = r.get("label") or {}
        if lab.get("source") not in HUMAN:
            continue
        open(os.path.join(out, "texts", r["id"] + ".txt"), "w").write(render(r))
        if lab["source"] == "don-review" and r["title"] in ANCHORS:
            anchors.append({"id": r["id"], "grade": lab["grade"]})
        elif only is None or r["id"] in only:
            ids.append(r["id"])
            truth[r["id"]] = {"grade": lab["grade"], "source": lab["source"], "title": r["title"]}
    assert len(anchors) == len(ANCHORS), anchors
    json.dump(anchors, open(os.path.join(out, "anchors.json"), "w"), indent=1)
    open(os.path.join(out, "ids.txt"), "w").write("\n".join(sorted(ids)) + "\n")
    json.dump(truth, open(os.path.join(out, "truth.json"), "w"), indent=1)
    print(len(anchors), "anchors;", len(ids), "to grade")
    ids = sorted(ids)
    random.Random(0).shuffle(ids)
    for fam in families:
        for k in range(n):
            brief(out, f"{fam}-{k + 1}", anchors, ids[k::n], rubric)


def brief(out, name, anchors, chunk, rubric="RUBRIC.md"):
    P = os.path.abspath(out)
    a = "\n".join(f"- {P}/texts/{x['id']}.txt  -> grade {x['grade']}" for x in anchors)
    c = "\n".join(f"- {P}/texts/{i}.txt" for i in chunk)
    open(os.path.join(out, name + ".brief.md"), "w").write(f"""# Grade the narrative flow of {len(chunk)} projects

You are a grader. Read-only except for your one output file. Do not open any file other than the ones
listed here (in particular nothing else under parts/autolabel/ or data/), and do not search the web.

1. Read the rubric: {os.path.dirname(P)}/{rubric}
2. Read these {len(anchors)} calibration examples, graded by the course author. Use them to set your scale:
{a}
3. Grade each project below A, B, C or D against the rubric. Read each one in full, start to end.
   Judge each on its own; do not aim for any particular spread of grades.
{c}
4. Write {P}/{name}.jsonl with one JSON object per line, one per project, in the order above:
   {{{{"id": "<file name without .txt>", "grade": "A|B|C|D", "confidence": "high|medium|low", "reason": "<at most 2 sentences naming what in the text decided it>"}}}}
   Append each line right after grading that project.
5. Then run: hc send {REPORT_TO} "{os.path.basename(P)} {name} done"
""")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--agents", type=int, default=7, help="grader agents per family")
    ap.add_argument("--families", default="claude,gemini")
    ap.add_argument("--only", help="file of project ids: grade only these (e.g. review-v3/clean-holdout-ids.txt)")
    ap.add_argument("--rubric", default="RUBRIC.md", help="rubric file in this folder, e.g. RUBRIC-v2.md")
    a = ap.parse_args()
    only = set(open(a.only).read().split()) if a.only else None
    main(os.path.join(os.path.dirname(__file__), a.out), a.agents, a.families.split(","), only, a.rubric)
