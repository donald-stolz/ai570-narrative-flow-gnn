"""Re-base the generated deck onto the Canvas template.

build_deck.js draws each slide's content on a plain 13.333 x 7.5 in page (generated.pptx). This script
moves that content onto the course template 'Deep Learning - Template for Slides.pptx':

- S1 is the template's own title slide with its fields filled in (title, team members, course,
  semester and year, instructor).
- S2..Sn use the template's 'Title and Content' layout (slideLayout2): the slide title goes into the
  layout's title placeholder, and the content shapes are mapped into the layout's safe area. The
  template's swoosh and Penn State logo occupy the bottom-right corner, so the area is
  x 0.92-11.9 in, y 1.5-6.15 in. The mapping is one uniform scale, applied to font sizes too, with
  floors of 14 pt for body text and 10 pt for captions.
- Theme colours in the content become fixed RGB values from the generated theme, so the template's
  Office palette cannot recolour them.
- Speaker notes, pictures and PowerPoint sections carry over from generated.pptx.

Usage: python rebase.py generated.pptx template.pptx out.pptx
String surgery only; no XML library round-trip, so namespace prefixes stay as written.
"""
import re
import sys
import zipfile
from xml.sax.saxutils import escape

GEN, TPL, OUT = sys.argv[1:4]
EMU = 914400
TITLE_FIELDS = {  # template text -> our text (title slide)
    "Your Title": "Graph Neural Network Evaluator for Narrative Flow",
    "Team member 1": "Donald Stolz",
    "Team member 2": "Storm Stokes",
    "(Semester, Year)": "(Fall 2026) · AI 570 · Team 10",
    "Instructor’s Name": "Instructor: Prof. Wenlei Bai",  # syllabus PDF in canvas/
}
# Old content frame (build_deck.js: MX = 0.6, TOP = 1.5, CW = 12.133) -> template safe area.
OLD_X0, OLD_Y0, OLD_W = 0.6 * EMU, 1.5 * EMU, 12.133 * EMU
NEW_X0, NEW_Y0, NEW_W = 0.92 * EMU, 1.5 * EMU, (11.9 - 0.92) * EMU
S = NEW_W / OLD_W

gen = zipfile.ZipFile(GEN)
tpl = zipfile.ZipFile(TPL)
g = lambda n: gen.read(n).decode("utf8")
t = lambda n: tpl.read(n).decode("utf8")
num = lambda n: int(re.search(r"(\d+)\.xml$", n)[1])

gen_slides = sorted((n for n in gen.namelist() if re.fullmatch(r"ppt/slides/slide\d+\.xml", n)), key=num)
N = len(gen_slides)
out = {}

# ---- theme colours of the generated deck (scheme name -> hex)
theme = g("ppt/theme/theme1.xml")
clr = {k: re.search(rf"<a:{k}>.*?(?:val|lastClr)=\"([0-9A-Fa-f]{{6}})\"", theme, re.S)[1]
       for k in ["dk1", "lt1", "dk2", "lt2"] + [f"accent{i}" for i in range(1, 7)]}
clr.update(tx1=clr["dk1"], bg1=clr["lt1"], tx2=clr["dk2"], bg2=clr["lt2"])


def fix_colours(x):
    x = re.sub(r'<a:schemeClr val="(\w+)"', lambda m: f'<a:srgbClr val="{clr[m[1]]}"', x)
    return x.replace("</a:schemeClr>", "</a:srgbClr>")


def scale_font(v):
    v = int(v)
    floor = 1400 if v >= 1400 else 1000
    return str(max(floor, int(round(v * S / 50)) * 50))


def transform(x):
    """Map content shapes into the template's safe area."""
    x = re.sub(r'<a:off x="(-?\d+)" y="(-?\d+)"/>', lambda m: '<a:off x="%d" y="%d"/>' % (
        NEW_X0 + (int(m[1]) - OLD_X0) * S, NEW_Y0 + (int(m[2]) - OLD_Y0) * S), x)
    x = re.sub(r'<a:ext cx="(\d+)" cy="(\d+)"/>', lambda m: '<a:ext cx="%d" cy="%d"/>' % (
        int(m[1]) * S, int(m[2]) * S), x)
    x = re.sub(r'<a:gridCol w="(\d+)"', lambda m: '<a:gridCol w="%d"' % (int(m[1]) * S), x)
    x = re.sub(r'<a:tr h="(\d+)"', lambda m: '<a:tr h="%d"' % (int(m[1]) * S), x)
    x = re.sub(r'(<a:(?:rPr|defRPr|endParaRPr)\b[^>]*?\ssz=")(\d+)"', lambda m: m[1] + scale_font(m[2]) + '"', x)
    x = re.sub(r'<a:spcPts val="(\d+)"', lambda m: '<a:spcPts val="%d"' % (int(m[1]) * S), x)
    return fix_colours(x)


def title_size(text):
    n = len(text)
    return 3600 if n <= 36 else 3200 if n <= 44 else 2800


def content_slide(i):
    x = g(f"ppt/slides/slide{i}.xml")
    x = re.sub(r"<p:bg>.*?</p:bg>", "", x, flags=re.S)
    head, rest = x.split("</p:grpSpPr>", 1)
    body, tail = rest.split("</p:spTree>", 1)
    sps = re.findall(r"<p:sp>.*?</p:sp>", body, re.S)
    is_ph = lambda m, kind: re.search(rf'<p:ph\b[^>]*type="{kind}"', m, re.S)
    title_sp = next((m for m in sps if is_ph(m, "title")), "")
    for m in sps:  # the title moves to the layout placeholder; the layout numbers the slide
        if m == title_sp or is_ph(m, "sldNum"):
            body = body.replace(m, "")
    title = "".join(re.findall(r"<a:t>([^<]*)</a:t>", title_sp))  # already XML-escaped
    plain = re.sub(r"&\w+;", "x", title)
    tsp = ('<p:sp><p:nvSpPr><p:cNvPr id="2" name="Title 1"/><p:cNvSpPr><a:spLocks noGrp="1"/></p:cNvSpPr>'
           '<p:nvPr><p:ph type="title"/></p:nvPr></p:nvSpPr><p:spPr/><p:txBody><a:bodyPr><a:normAutofit/></a:bodyPr>'
           f'<a:lstStyle/><a:p><a:r><a:rPr lang="en-US" sz="{title_size(plain)}" dirty="0"/><a:t>{title}</a:t></a:r></a:p>'
           '</p:txBody></p:sp>')
    body = transform(body)
    ids = iter(range(3, 10000))
    body = re.sub(r'<p:cNvPr id="\d+"', lambda m: f'<p:cNvPr id="{next(ids)}"', body)
    return head + "</p:grpSpPr>" + tsp + body + "</p:spTree>" + tail


# ---- slides and their relationships
LAYOUT2 = '<Relationship Id="rIdL" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slideLayout" Target="../slideLayouts/slideLayout2.xml"/>'
NOTES_REL = '<Relationship Id="rIdN" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/notesSlide" Target="../notesSlides/notesSlide{i}.xml"/>'
for i in range(1, N + 1):
    if i == 1:
        x = t("ppt/slides/slide1.xml")
        for a, b in TITLE_FIELDS.items():
            assert x.count(f">{a}<") + x.count(a) >= 1, a
            x = x.replace(a, escape(b))
        rels = t("ppt/slides/_rels/slide1.xml.rels").replace("</Relationships>", NOTES_REL.format(i=1) + "</Relationships>")
    else:
        x = content_slide(i)
        rels = g(f"ppt/slides/_rels/slide{i}.xml.rels")
        rels = re.sub(r"<Relationship [^>]*slideLayout[^>]*/>", LAYOUT2, rels)
    out[f"ppt/slides/slide{i}.xml"] = x
    out[f"ppt/slides/_rels/slide{i}.xml.rels"] = rels
    out[f"ppt/notesSlides/notesSlide{i}.xml"] = g(f"ppt/notesSlides/notesSlide{i}.xml")
    out[f"ppt/notesSlides/_rels/notesSlide{i}.xml.rels"] = g(f"ppt/notesSlides/_rels/notesSlide{i}.xml.rels")
for n in gen.namelist():
    if n.startswith("ppt/media/"):
        out[n] = gen.read(n)

# ---- presentation.xml: slide list and sections
pres = t("ppt/presentation.xml")
prels = t("ppt/_rels/presentation.xml.rels")
prels = re.sub(r'<Relationship [^>]*relationships/slide"[^>]*/>', "", prels)
prels = prels.replace("</Relationships>", "".join(
    f'<Relationship Id="rIdS{i}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slide" Target="slides/slide{i}.xml"/>'
    for i in range(1, N + 1)) + "</Relationships>")
pres = re.sub(r"<p:sldIdLst>.*?</p:sldIdLst>",
              "<p:sldIdLst>" + "".join(f'<p:sldId id="{255 + i}" r:id="rIdS{i}"/>' for i in range(1, N + 1)) + "</p:sldIdLst>",
              pres, flags=re.S)
gp = g("ppt/presentation.xml")
gen_ids = re.findall(r'<p:sldId id="(\d+)"', gp)
sections = re.search(r'<p:ext uri="\{521415D9-36F7-43E2-AB2F-B90AF26B5E84\}">.*?</p:ext>', gp, re.S)
if sections:
    sec = re.sub(r'<p14:sldId id="(\d+)"/>', lambda m: f'<p14:sldId id="{255 + gen_ids.index(m[1]) + 1}"/>', sections[0])
    pres = pres.replace("<p:extLst>", "<p:extLst>" + sec, 1) if "<p:extLst>" in pres else pres.replace(
        "</p:presentation>", "<p:extLst>" + sec + "</p:extLst></p:presentation>")
out["ppt/presentation.xml"] = pres
out["ppt/_rels/presentation.xml.rels"] = prels

# ---- content types and document properties
ct = t("[Content_Types].xml")
ct = re.sub(r'<Override PartName="/ppt/(?:slides/slide|notesSlides/notesSlide)\d+\.xml"[^>]*/>', "", ct)
if 'Extension="png"' not in ct:
    ct = ct.replace("<Default ", '<Default Extension="png" ContentType="image/png"/><Default ', 1)
ct = ct.replace("</Types>", "".join(
    f'<Override PartName="/ppt/slides/slide{i}.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.slide+xml"/>'
    f'<Override PartName="/ppt/notesSlides/notesSlide{i}.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.notesSlide+xml"/>'
    for i in range(1, N + 1)) + "</Types>")
out["[Content_Types].xml"] = ct
app = t("docProps/app.xml")
app = re.sub(r"<Slides>\d+</Slides>", f"<Slides>{N}</Slides>", app)
app = re.sub(r"<Notes>\d+</Notes>", f"<Notes>{N}</Notes>", app)
out["docProps/app.xml"] = app
out["docProps/core.xml"] = g("docProps/core.xml")

# ---- write: template parts, minus its own slides, plus ours
with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED) as z:
    names = ["[Content_Types].xml"] + [n for n in tpl.namelist() if n != "[Content_Types].xml"]
    for n in names:
        if re.match(r"ppt/(slides|notesSlides)/(_rels/)?\w+\.xml(\.rels)?$", n) and n not in out:
            continue  # template slide not used
        z.writestr(n, out.pop(n) if n in out else tpl.read(n))
    for n, v in out.items():
        z.writestr(n, v)
print(f"rebased {N} slides onto the template -> {OUT} (content scale {S:.3f})")
