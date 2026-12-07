// Builds slides/Donald Stolz-Storm Stokes-slides.pptx: one slide per S-id in the video's
// OUTLINE.md (S1..S28, the contract), speaker notes = that slide's SCRIPT.md text.
// Inputs: src/slides.json (from parse_video.py), ../figures/*.png.
// Run: PPTX_SKILL=<pptx skill dir> NODE_PATH=<dir with pptxgenjs> node build_deck.js
//
// Rules carried in the code:
// - [RESULT: Rnn, ...] markers are copied verbatim from the outline (resultMark), never typed by hand.
// - Final deck: every number is from RESULTS.md or data/LABELS.md (run of 2026-12-06); no markers left.
const path = require("path");
const fs = require("fs");
const pptxgen = require("pptxgenjs");
const { applyTheme } = require(process.env.PPTX_SKILL + "/scripts/apply_theme.js");

// Intermediate: rebase.py moves it onto the Canvas template and writes the deliverable.
const OUT = path.resolve(__dirname, "generated.pptx");
const FIG = path.resolve(__dirname, "..", "figures");
const SPEC = JSON.parse(fs.readFileSync(path.join(__dirname, "src", "slides.json"), "utf8"));

// Colors tie to the graph figures: node blue (accent1), similarity-edge orange (accent2), ink (dk2).
const THEME = {
  name: "Narrative Flow",
  // Calibri throughout: the ONLYOFFICE render used for QA here garbles Cambria/Caladea.
  headFontFace: "Calibri",
  bodyFontFace: "Calibri",
  colors: {
    // dk2 = Penn State navy, as in the template art.
    dk1: "1B2430", lt1: "FFFFFF", dk2: "1E407C", lt2: "EEF2F6",
    accent1: "2A7DE1", accent2: "F07832", accent3: "6B7785", accent4: "BFD8F6",
    accent5: "FCDCC6", accent6: "D99A00", hlink: "2A7DE1", folHlink: "6B7785",
  },
};
const HEX = THEME.colors;

const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE"; // 13.333 x 7.5 in
pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
pres.title = "Graph Neural Network Evaluator for Narrative Flow";
pres.author = "Donald Stolz, Storm Stokes";
pres.subject = "AI 570 Deep Learning, Final Project, Team 10";
const C = pres.SchemeColor;
const W = 13.333, H = 7.5, MX = 0.6, CW = W - 2 * MX;
const TOP = 1.5;

// ---------------------------------------------------------------- layouts
const slideNum = (color) => ({ x: W - 1.1, y: H - 0.48, w: 0.5, h: 0.3, fontSize: 10, color, align: "right" });
pres.defineSlideMaster({
  title: "TITLE", background: { color: HEX.dk2 },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: MX, y: 1.7, w: 8.4, h: 2.2,
      fontSize: 44, bold: true, align: "left", color: C.background1, valign: "bottom", margin: 0 }, text: "" } },
    { placeholder: { options: { name: "body", type: "body", x: MX, y: 4.2, w: 8.4, h: 1.6,
      fontSize: 20, color: C.accent4, valign: "top", margin: 0 }, text: "" } },
  ],
});
pres.defineSlideMaster({
  title: "DARK", background: { color: HEX.dk2 },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: MX, y: 0.35, w: CW, h: 1.0,
      fontSize: 36, bold: true, align: "left", color: C.background1, valign: "middle", margin: 0 }, text: "" } },
  ],
  slideNumber: slideNum("AEB8C4"),
});
pres.defineSlideMaster({
  title: "CONTENT", background: { color: HEX.lt1 },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: MX, y: 0.35, w: CW, h: 1.0,
      fontSize: 36, bold: true, align: "left", color: C.text1, valign: "middle", margin: 0 }, text: "" } },
    { text: { text: "Team 10 · AI 570 Deep Learning · Graph Neural Network Evaluator for Narrative Flow",
      options: { x: MX, y: H - 0.48, w: 9, h: 0.3, fontSize: 10, color: C.accent3, margin: 0 } } },
  ],
  slideNumber: slideNum(HEX.accent3),
});

// ---------------------------------------------------------------- helpers
const AMBER_TXT = "7A5200";
// Exact [RESULT: Rnn, ...] marker for id rid, taken from slide sid's outline bullets or figure line.
function resultMark(sid, rid) {
  const s = SPEC[sid];
  for (const t of [...s.bullets, s.figure]) {
    const m = t.match(new RegExp("\\[RESULT: " + rid + ",[^\\]]*\\]"));
    if (m) return m[0];
  }
  throw new Error(`${sid}: no marker for ${rid} in the outline`);
}
// Run parts: plain strings, {chk}: unverified-number tag, {b}: bold, {sup}/{sub}, {mono}, {text, opt}.
function runs(parts, base = {}) {
  return parts.map((p) => {
    if (typeof p === "string") return { text: p, options: { ...base } };
    if (p.chk) return { text: ` [CHECK: ${p.chk}]`, options: { ...base, color: AMBER_TXT, bold: true, fontSize: Math.max(12, (base.fontSize || 18) - 4) } };
    if (p.b) return { text: p.b, options: { ...base, bold: true } };
    if (p.sup) return { text: p.sup, options: { ...base, superscript: true } };
    if (p.sub) return { text: p.sub, options: { ...base, subscript: true } };
    if (p.mono) return { text: p.mono, options: { ...base, fontFace: "Courier New" } };
    return { text: p.text, options: { ...base, ...p.opt } };
  });
}
function bullets(slide, items, o) {
  const size = o.size || 18, color = o.color || C.text1;
  const out = [];
  items.forEach((it, i) => {
    const rs = runs(Array.isArray(it) ? it : [it], { fontSize: size, color });
    rs[0].options = { ...rs[0].options, bullet: { indent: 18 }, paraSpaceAfter: o.gap === undefined ? 10 : o.gap };
    rs[rs.length - 1].options.breakLine = i < items.length - 1;
    out.push(...rs);
  });
  slide.addText(out, { x: o.x, y: o.y, w: o.w, h: o.h, valign: "top", margin: 0, isTextBox: true, objectName: o.name || "bullets" });
}
// Dashed amber box holding [RESULT: ...] markers verbatim; replaced after the real run.
function result(slide, texts, o) {
  const arr = Array.isArray(texts) ? texts : [texts];
  const rs = arr.map((t, i) => ({ text: t, options: { breakLine: i < arr.length - 1, paraSpaceAfter: 6, fontSize: o.size || 16, color: AMBER_TXT } }));
  slide.addText(rs, { x: o.x, y: o.y, w: o.w, h: o.h, shape: pres.ShapeType.rect,
    fill: { color: "FFF6E0" }, line: { color: HEX.accent6, width: 1.5, dashType: "dash" },
    align: o.align || "left", valign: "middle", margin: 10, isTextBox: true, objectName: "result-placeholder" });
}
function card(slide, o) {
  slide.addShape(pres.ShapeType.roundRect, { x: o.x, y: o.y, w: o.w, h: o.h, rectRadius: 0.08,
    fill: { color: o.fill || HEX.lt2 }, line: o.line ? { color: o.line, width: 1 } : { type: "none" }, objectName: o.name || "card" });
}
function textIn(slide, text, o) {
  slide.addText(Array.isArray(text) ? runs(text, { fontSize: o.size || 16, color: o.color || C.text1, bold: o.bold }) : text, {
    x: o.x, y: o.y, w: o.w, h: o.h, fontSize: o.size || 16, color: o.color || C.text1, bold: !!o.bold,
    align: o.align || "left", valign: o.valign || "top", margin: 0,
    isTextBox: true, italic: !!o.italic, objectName: o.name || "text" });
}
function box(slide, text, o) {
  slide.addText(Array.isArray(text) ? runs(text, { fontSize: o.size || 15, color: o.color || C.text1, bold: o.bold }) : text, {
    x: o.x, y: o.y, w: o.w, h: o.h, shape: pres.ShapeType.roundRect, rectRadius: 0.08,
    fill: { color: o.fill || HEX.lt2 }, line: o.line ? { color: o.line, width: 1.25 } : { type: "none" },
    fontSize: o.size || 15, color: o.color || C.text1, bold: !!o.bold, align: "center", valign: "middle",
    margin: 4, isTextBox: true, objectName: o.name || "diagram-box" });
}
function arrow(slide, x1, y1, x2, y2, color = HEX.accent3) {
  slide.addShape(pres.ShapeType.line, { x: Math.min(x1, x2), y: Math.min(y1, y2), w: Math.abs(x2 - x1) || 0.001, h: Math.abs(y2 - y1) || 0.001,
    flipH: x2 < x1, flipV: y2 < y1, line: { color, width: 2, endArrowType: "triangle" }, objectName: "arrow" });
}
function line(slide, x1, y1, x2, y2, color = HEX.accent3, width = 3) {
  slide.addShape(pres.ShapeType.line, { x: Math.min(x1, x2), y: Math.min(y1, y2), w: Math.abs(x2 - x1) || 0.001, h: Math.abs(y2 - y1) || 0.001,
    line: { color, width }, objectName: "edge" });
}
// Graph node (the deck's motif): a filled circle, optional label inside.
function node(slide, cx, cy, d, o = {}) {
  const opts = { x: cx - d / 2, y: cy - d / 2, w: d, h: d, shape: pres.ShapeType.ellipse,
    fill: { color: o.fill || HEX.accent1 }, line: o.lineW === 0 ? { type: "none" } : { color: o.lineColor || HEX.lt1, width: o.lineW || 1.5 },
    fontSize: o.size || 16, bold: true, color: C.background1, align: "center", valign: "middle", margin: 0, objectName: "node" };
  if (o.label !== undefined) slide.addText(String(o.label), { ...opts, isTextBox: true });
  else slide.addShape(pres.ShapeType.ellipse, opts);
}
function image(slide, file, o) {
  slide.addImage({ path: path.join(FIG, file), x: o.x, y: o.y, w: o.w, h: o.h, altText: o.alt, objectName: "figure" });
  if (o.caption) textIn(slide, o.caption, { x: o.x, y: o.y + o.h + 0.05, w: o.w, h: 0.35, size: 12, color: C.accent3, italic: true });
}
function table(slide, header, rows, o) {
  const hdr = header.map((t) => ({ text: t, options: { bold: true, color: HEX.lt1, fill: { color: HEX.dk2 }, fontSize: o.hsize || o.size || 15 } }));
  const body = rows.map((r, i) => r.map((c) => {
    const cell = typeof c === "object" ? c : { text: String(c) };
    return { text: cell.text, options: { fontSize: o.size || 15, color: cell.color || HEX.dk1, bold: !!cell.bold,
      fill: { color: i % 2 ? HEX.lt2 : HEX.lt1 }, align: cell.align } };
  }));
  slide.addTable([hdr, ...body], { x: o.x, y: o.y, w: o.w, colW: o.colW, rowH: o.rowH || 0.45, valign: "middle",
    border: { type: "solid", pt: 0.75, color: "D5DCE4" }, margin: [3, 6, 3, 6], fontFace: "Calibri", objectName: "table" });
}

// ---------------------------------------------------------------- slides (S1..S28)
const S = [];
const add = (sid, layout, draw, title) => S.push({ sid, layout, draw, title });

add("S1", "TITLE", (s) => {
  s.addText("Graph Neural Network Evaluator for Narrative Flow", { placeholder: "title" });
  s.addText([
    { text: "Team 10: Donald Stolz, Storm Stokes", options: { breakLine: true, paraSpaceAfter: 8 } },
    { text: "AI 570 Deep Learning, Fall 2026, Penn State", options: { color: "AEB8C4", fontSize: 18 } },
  ], { placeholder: "body" });
  const ys = 5.9, xs = [9.7, 10.35, 11.0, 11.65, 12.3], ds = [0.32, 0.5, 0.28, 0.44, 0.36];
  line(s, xs[0], ys, xs[4], ys, "5A6878", 3);
  for (let i = 0; i < 5; i++) node(s, xs[i], ys, ds[i], { fill: i === 1 || i === 3 ? HEX.accent2 : HEX.accent1, lineColor: HEX.dk2, lineW: 2 });
}, "");

add("S2", "CONTENT", (s) => {
  // Three panels: a project page -> its section graph -> a grade.
  const y = TOP + 0.05, h = 2.45, w1 = 3.0, w2 = 4.9, w3 = 2.6, gap = (CW - w1 - w2 - w3) / 2;
  const x1 = MX, x2 = x1 + w1 + gap, x3 = x2 + w2 + gap;
  card(s, { x: x1, y, w: w1, h });
  textIn(s, "Build a Claude Video Research Agent", { x: x1 + 0.2, y: y + 0.15, w: w1 - 0.4, h: 0.55, size: 14, bold: true });
  ["Intro", "1. Before We Start", "2. Choose Your Research Sources", "…", "Mission accomplished"].forEach((t, i) => {
    const yy = y + 0.85 + i * 0.3;
    node(s, x1 + 0.35, yy + 0.13, 0.16, { fill: i === 0 || i === 4 ? HEX.accent2 : HEX.accent1, lineW: 0 });
    textIn(s, t, { x: x1 + 0.6, y: yy, w: w1 - 0.8, h: 0.27, size: 12, valign: "middle" });
  });
  arrow(s, x1 + w1 + 0.1, y + h / 2, x2 - 0.1, y + h / 2);
  const gh = h - 0.1, gw = gh * 580 / 360;
  image(s, "run/c11_1.png", { x: x2 + (w2 - gw) / 2, y: y + 0.05, w: gw, h: gh,
    alt: "One project's section graph: sections in order, sequence edges solid grey, intro-conclusion and similarity edges dashed orange" });
  arrow(s, x2 + w2 + 0.1, y + h / 2, x3 - 0.1, y + h / 2);
  box(s, "A / B / C / D", { x: x3, y: y + 0.55, w: w3, h: 1.35, size: 26, bold: true, fill: HEX.accent2, color: C.background1 });
  [["A project page", x1, w1], ["Its section graph", x2, w2], ["A narrative-flow grade", x3, w3]].forEach(([t, x, w]) =>
    textIn(s, t, { x, y: y + h + 0.05, w, h: 0.3, size: 13, color: C.accent3, italic: true, align: "center" }));
  const b = SPEC.S2.bullets.map((t) => { const k = t.indexOf(": "); return [{ b: t.slice(0, k + 2) }, t.slice(k + 2)]; });
  bullets(s, b, { x: MX, y: 4.45, w: CW, h: 2.0, size: 17, gap: 6 });
});

add("S3", "CONTENT", (s) => {
  const b = SPEC.S3.bullets;
  textIn(s, [{ b: b[0] }], { x: MX, y: TOP + 0.1, w: 6.4, h: 1.3, size: 22 });
  card(s, { x: MX, y: 3.0, w: 6.4, h: 1.9, fill: HEX.accent5 });
  bullets(s, [b[1], b[2]], { x: MX + 0.3, y: 3.2, w: 5.8, h: 1.6, size: 19, gap: 10 });
  textIn(s, b[3], { x: MX, y: 5.2, w: 6.4, h: 0.8, size: 19 });
  const secs = ["Intro", "1. Before We Start", "2. Choose Your Research Sources", "3. Install the Research Toolchain",
    "4. Scan Links and Download Clips", "5. Create Screenshots and Transcripts", "6. Build Evidence-Backed Content Cards",
    "Secret mission", "Mission accomplished", "Before you go"];
  const x = 7.6, w = 5.13, y0 = TOP + 0.1;
  card(s, { x, y: y0, w, h: 4.6 });
  textIn(s, "Build a Claude Video Research Agent", { x: x + 0.3, y: y0 + 0.2, w: w - 0.6, h: 0.45, size: 18, bold: true });
  secs.forEach((t, i) => {
    const yy = y0 + 0.75 + i * 0.37;
    if (i < secs.length - 1) line(s, x + 0.45, yy + 0.17, x + 0.45, yy + 0.54, "B8C2CE", 2);
    node(s, x + 0.45, yy + 0.17, 0.22, { fill: i === 0 || i >= 7 ? HEX.accent2 : HEX.accent1, lineW: 0 });
    textIn(s, t, { x: x + 0.75, y: yy, w: w - 1.0, h: 0.34, size: 14, valign: "middle" });
  });
  textIn(s, "Sections of one published NextWork project, from its content JSON", { x, y: y0 + 4.65, w, h: 0.3, size: 12, color: C.accent3, italic: true });
});

add("S4", "CONTENT", (s) => {
  const b = SPEC.S4.bullets;
  card(s, { x: MX, y: TOP + 0.05, w: 7.9, h: 1.85 });
  textIn(s, [{ b: "Problem statement: " }, b[0].replace(/^Problem statement: /, "")], { x: MX + 0.3, y: TOP + 0.2, w: 7.3, h: 1.55, size: 19, valign: "middle" });
  [["85%", "exact accuracy"], ["90%", "within one tier"]].forEach(([n, l], i) => {
    const x = 8.85 + i * 2.0;
    card(s, { x, y: TOP + 0.05, w: 1.88, h: 1.85 });
    textIn(s, n, { x, y: TOP + 0.15, w: 1.88, h: 0.9, size: 40, bold: true, color: C.accent1, align: "center", valign: "middle" });
    textIn(s, l, { x: x + 0.1, y: TOP + 1.1, w: 1.68, h: 0.6, size: 14, align: "center" });
  });
  textIn(s, "Proposal targets (goals)", { x: 8.85, y: TOP + 1.95, w: 3.88, h: 0.3, size: 12, color: C.accent3, italic: true, align: "center" });
  const ch = b.slice(2, 5).map((t) => { const m = t.match(/^Challenge \d, (\w+): (.*)$/); return [m[1][0].toUpperCase() + m[1].slice(1), m[2]]; });
  const cw = (CW - 0.6) / 3, y = 4.0, h = 2.45;
  ch.forEach(([head, text], i) => {
    const x = MX + i * (cw + 0.3);
    card(s, { x, y, w: cw, h });
    node(s, x + 0.45, y + 0.42, 0.5, { label: i + 1, size: 16, fill: i === 2 ? HEX.accent2 : HEX.accent1 });
    textIn(s, head, { x: x + 0.85, y: y + 0.2, w: cw - 1.05, h: 0.45, size: 18, bold: true, valign: "middle" });
    textIn(s, text.charAt(0).toUpperCase() + text.slice(1), { x: x + 0.25, y: y + 0.8, w: cw - 0.5, h: h - 0.95, size: 15 });
  });
});

add("S5", "CONTENT", (s) => {
  table(s, ["Paper", "Idea", "What this project takes from it"], [
    [{ text: "Nadeem et al. (2019)", bold: true }, "Discourse-aware neural essay scoring", "Simpler models can win when labeled data is small: keep strong baselines"],
    [{ text: "Farag et al. (2018)", bold: true }, "Coherence model on neighbouring sentences, tested on text made incoherent on purpose", "A planted-order check before trusting real labels"],
    [{ text: "Liu et al. (2023)", bold: true }, "A GCN over document graphs for coherence assessment and essay scoring", "Graph layers over a document's parts"],
  ], { x: MX, y: TOP + 0.05, w: CW, colW: [2.6, 4.8, 4.733], rowH: [0.5, 0.85, 0.85, 0.85], size: 16 });
  card(s, { x: MX, y: 5.1, w: CW, h: 0.75, fill: HEX.accent5 });
  textIn(s, [{ b: "What is different here: " }, "hands-on technical projects, not essays; sections as nodes"],
    { x: MX + 0.3, y: 5.1, w: CW - 0.6, h: 0.75, size: 19, valign: "middle" });
  // Don confirmed (2026-12-05): the dataset is not used in other published work.
  textIn(s, [SPEC.S5.bullets[4].replace(/\s*\(confirmed by Don\)$/, "")],
    { x: MX, y: 6.05, w: CW, h: 0.45, size: 17 });
});

add("S5a", "CONTENT", (s) => {
  const stages = ["Content JSON", "Section graph", "GNN", "A / B / C / D"];
  const bw = 2.45, gap = (CW - 4 * bw) / 3, y = TOP + 0.05;
  stages.forEach((t, i) => {
    const x = MX + i * (bw + gap);
    box(s, t, { x, y, w: bw, h: 0.85, size: 20, bold: true, fill: i === 3 ? HEX.accent2 : (i === 2 ? HEX.accent1 : HEX.lt2), color: i >= 2 ? C.background1 : C.text1 });
    if (i < 3) arrow(s, x + bw + 0.08, y + 0.42, x + bw + gap - 0.08, y + 0.42);
  });
  const items = SPEC.S5a.bullets.slice(1).map((t) => t.replace(/^Contribution \d: /, ""));
  const cw = (CW - 0.3) / 2, ch = 1.85;
  items.forEach((t, i) => {
    const x = MX + (i % 2) * (cw + 0.3), yy = 2.75 + Math.floor(i / 2) * (ch + 0.25);
    card(s, { x, y: yy, w: cw, h: ch });
    node(s, x + 0.5, yy + ch / 2, 0.6, { label: i + 1, size: 18, fill: HEX.accent1 });
    textIn(s, t.charAt(0).toUpperCase() + t.slice(1), { x: x + 1.05, y: yy + 0.15, w: cw - 1.3, h: ch - 0.3, size: 17, valign: "middle" });
  });
});

add("S5b", "CONTENT", (s) => {
  const items = SPEC.S5b.bullets.map((t) => { const k = t.indexOf(": "); return [t.slice(0, k), t.slice(k + 2)]; });
  const cw = (CW - 0.6) / 3, y = TOP + 0.15, h = 4.6;
  items.forEach(([head, text], i) => {
    const x = MX + i * (cw + 0.3);
    card(s, { x, y, w: cw, h });
    node(s, x + cw / 2, y + 0.75, 0.9, { label: ["N", "L", "R"][i], size: 24, fill: i === 2 ? HEX.accent2 : HEX.accent1 });
    textIn(s, head, { x: x + 0.25, y: y + 1.4, w: cw - 0.5, h: 0.5, size: 20, bold: true, align: "center" });
    textIn(s, text.charAt(0).toUpperCase() + text.slice(1), { x: x + 0.3, y: y + 2.0, w: cw - 0.6, h: h - 2.2, size: 17, align: "center" });
  });
});

add("S7", "CONTENT", (s) => {
  const b = SPEC.S7.bullets;
  bullets(s, b.slice(0, 4), { x: MX, y: TOP + 0.1, w: 5.6, h: 5.0, size: 18 });
  const x = 6.6, w = 6.13;
  card(s, { x, y: TOP + 0.05, w, h: 5.1, fill: "F6F8FA", line: "D5DCE4" });
  const tree = [
    ["{", ""], ["  id, title, url, version,", ""], ["  author_type, label: {grade, ...},", ""], ["  project: {", ""],
    ["    intro: {blocks: [10]}", "paragraph, image, ..."], ["    steps: [6] {title, blocks}", "one node each"],
    ["    secretMission: {blocks}", ""], ["    missionAccomplished: {blocks}", ""], ["    beforeYouGo: {blocks}", "sometimes"],
    ["  }", ""], ["}", ""],
  ];
  const rs = [];
  tree.forEach(([code, note], i) => {
    rs.push({ text: code, options: { fontFace: "Courier New", fontSize: 14, color: HEX.dk1, breakLine: !note && i < tree.length - 1 } });
    if (note) rs.push({ text: "  ← " + note, options: { fontSize: 13, color: HEX.accent2, bold: true, breakLine: i < tree.length - 1 } });
  });
  s.addText(rs, { x: x + 0.25, y: TOP + 0.25, w: w - 0.4, h: 4.3, valign: "top", margin: 0, paraSpaceAfter: 3, isTextBox: true, objectName: "json-tree" });
  textIn(s, "Build a Claude Video Research Agent (a published project), collapsed to two levels",
    { x: x + 0.25, y: TOP + 4.6, w: w - 0.5, h: 0.4, size: 12, color: C.accent3, italic: true });
});

add("S10", "CONTENT", (s) => {
  const b = SPEC.S10.bullets;
  bullets(s, [b[0], b[2]], { x: MX, y: TOP + 0.05, w: CW, h: 1.6, size: 18 });
  const y = 3.35, bw = 2.05, gap = 0.47;
  const stages = [["Section text", HEX.lt2], ["Chunks of at most 250 word pieces", HEX.lt2], ["all-MiniLM-L6-v2 (frozen)", HEX.accent1], ["Mean over chunks", HEX.lt2], ["384-d vector", HEX.accent4]];
  stages.forEach(([t, f], i) => {
    const x = MX + i * (bw + gap);
    box(s, t, { x, y, w: bw, h: 1.0, size: 15, bold: i === 2, fill: f, color: i === 2 ? C.background1 : C.text1 });
    if (i < stages.length - 1) arrow(s, x + bw + 0.05, y + 0.5, x + bw + gap - 0.05, y + 0.5);
  });
  const y2 = 4.95;
  box(s, [{ b: "+ 14 structural features" }, "\n1 position · 5 section type · 1 log word count · 7 block-type counts"],
    { x: MX, y: y2, w: 8.0, h: 1.2, size: 15, fill: HEX.accent5 });
  arrow(s, MX + 8.05, y2 + 0.6, MX + 8.6, y2 + 0.6);
  box(s, [{ b: "398 features" }, "\nper node"], { x: MX + 8.65, y: y2, w: 3.48, h: 1.2, size: 20, fill: HEX.dk2, color: C.background1 });
});

// Verified: parts/data/NOTES.md (empty sections, >= 3 nodes), data/graphs.py (log1p counts,
// fit_count_scaler on fitting graphs, L2-normalised mean of chunk embeddings, duplicate groups by
// url / normalised title / cosine >= 0.95), notebook 07_train_helpers.py (balanced class weights).
add("S11a", "CONTENT", (s) => {
  const rows = SPEC.S11a.bullets.map((t) => { const k = t.indexOf(": "); return [t.slice(0, k), t.slice(k + 2)]; })
    // Source notes in the outline, "(`file` ...)", stay off the slide.
    .map(([k, v]) => [k, v.replace(/\s*\([^)]*`[^)]*\)/g, "")])
    .map(([k, v]) => [{ text: k, bold: true }, v.charAt(0).toUpperCase() + v.slice(1)]);
  table(s, ["Check", "What was found or done"], rows, { x: MX, y: TOP + 0.05, w: CW, colW: [2.3, 9.833], rowH: [0.5, 0.75, 1.05, 1.05, 0.75], size: 16 });
  textIn(s, "Dataset statistics: grade counts and sections per project on the dataset slide; edge similarities on the edges slide.",
    { x: MX, y: 6.1, w: CW, h: 0.4, size: 14, color: C.accent3, italic: true });
});

add("S12", "CONTENT", (s) => {
  const Y = { text: "✓", color: HEX.accent1, bold: true, align: "center" }, N = { text: "–", color: "A0AAB4", align: "center" };
  const p = (t) => ({ text: t, align: "right" });
  table(s, ["Model", "Words only", "Section features", "Section order", "Graph edges", "Parameters"], [
    [{ text: "TF-IDF + logistic regression", bold: true }, Y, N, N, N, p("–")],
    [{ text: "Mean-pooled MLP", bold: true }, N, Y, N, N, p("51,588")],
    [{ text: "Bidirectional GRU", bold: true }, N, Y, Y, N, p("178,692")],
    [{ text: "GCN", bold: true }, N, Y, Y, Y, p("59,844")],
    [{ text: "GAT (learned attention per edge)", bold: true }, N, Y, Y, Y, p("68,260")],
  ], { x: MX, y: TOP + 0.1, w: CW, colW: [3.733, 1.6, 1.9, 1.7, 1.6, 1.6], rowH: 0.55, size: 17 });
  textIn(s, [{ b: "Two more rows in the results tables: " }, "GCN with sequence edges only (ablation), and \u201cAuthor type only\u201d (a reference, not a model)"],
    { x: MX, y: 5.3, w: CW, h: 0.5, size: 17 });
  textIn(s, "Each row sees more structure than the one above. Parameter counts at default sizes, 398 features, 4 classes.",
    { x: MX, y: 5.95, w: CW, h: 0.4, size: 14, color: C.accent3 });
});

add("S13", "CONTENT", (s) => {
  const y = TOP + 0.05, bw = 1.95, gap = 0.5;
  const stages = [["X, A, mask", HEX.lt2], ["GraphConv 128", HEX.accent1], ["GraphConv 64", HEX.accent1], ["Masked mean + max readout", HEX.lt2], ["Dense softmax (A–D)", HEX.accent2]];
  stages.forEach(([t, f], i) => {
    const x = MX + i * (bw + gap);
    box(s, t, { x, y, w: bw, h: 0.95, size: 16, bold: true, fill: f, color: f === HEX.lt2 ? C.text1 : C.background1 });
    if (i < stages.length - 1) arrow(s, x + bw + 0.05, y + 0.47, x + bw + gap - 0.05, y + 0.47);
  });
  const cw = (CW - 0.4) / 2, y2 = 2.75, h2 = 1.95;
  card(s, { x: MX, y: y2, w: cw, h: h2 });
  textIn(s, "GCN layer (Kipf & Welling, 2017)", { x: MX + 0.3, y: y2 + 0.15, w: cw - 0.6, h: 0.45, size: 18, bold: true, color: C.accent1 });
  textIn(s, ["H′ = σ(D", { sup: "−1/2" }, " Â D", { sup: "−1/2" }, " H W)"], { x: MX + 0.3, y: y2 + 0.6, w: cw - 0.6, h: 0.6, size: 24 });
  textIn(s, "A degree-normalised average over neighbours", { x: MX + 0.3, y: y2 + 1.25, w: cw - 0.6, h: 0.55, size: 16 });
  const x2 = MX + cw + 0.4;
  card(s, { x: x2, y: y2, w: cw, h: h2 });
  textIn(s, "GAT layer (Veličković et al., 2018)", { x: x2 + 0.3, y: y2 + 0.15, w: cw - 0.6, h: 0.45, size: 18, bold: true, color: C.accent2 });
  textIn(s, ["α", { sub: "ij" }, " = softmax", { sub: "j" }, "(LeakyReLU(a", { sup: "T" }, "[W h", { sub: "i" }, " ‖ W h", { sub: "j" }, "]))"], { x: x2 + 0.3, y: y2 + 0.6, w: cw - 0.6, h: 0.6, size: 22 });
  textIn(s, "Each node learns a weight per neighbour, softmax over neighbours, four heads", { x: x2 + 0.3, y: y2 + 1.25, w: cw - 0.6, h: 0.6, size: 16 });
  // Verified: parts/gnn/gnn.py build_gcn / build_gat signatures and activations.
  bullets(s, [
    [{ b: "Chosen by cross-validation: " }, "GCN 128-64 units, similarity \u2265 0.7. GAT 32 units \u00d7 4 heads, similarity \u2265 0.6"],
    [{ b: "Activations: " }, "GCN uses ReLU, GAT uses ELU. Dropout and L2 weight decay on both"],
  ], { x: MX, y: 4.95, w: CW, h: 1.0, size: 16, gap: 4 });
  textIn(s, "Own implementations of the paper equations; the attention layer is checked against a loop-based NumPy version.",
    { x: MX, y: 6.05, w: CW, h: 0.35, size: 14, color: C.accent3 });
});

add("S16", "CONTENT", (s) => {
  bullets(s, SPEC.S16.bullets, { x: MX, y: TOP + 0.1, w: 6.6, h: 4.8, size: 18 });
  const g = ["A", "B", "C", "D"], cs = 0.78, x0 = 8.6, y0 = TOP + 0.75;
  textIn(s, "Predicted", { x: x0, y: TOP + 0.05, w: cs * 4, h: 0.3, size: 13, color: C.accent3, align: "center" });
  textIn(s, "True", { x: x0 - 1.1, y: y0 + cs * 1.6, w: 0.55, h: 0.35, size: 13, color: C.accent3 });
  g.forEach((l, i) => {
    textIn(s, l, { x: x0 + i * cs, y: y0 - 0.38, w: cs, h: 0.32, size: 14, bold: true, align: "center" });
    textIn(s, l, { x: x0 - 0.4, y: y0 + i * cs, w: 0.3, h: cs, size: 14, bold: true, align: "center", valign: "middle" });
    g.forEach((_, j) => {
      const d = Math.abs(i - j), f = d === 0 ? HEX.accent1 : d === 1 ? HEX.accent4 : HEX.accent5;
      s.addShape(pres.ShapeType.rect, { x: x0 + j * cs, y: y0 + i * cs, w: cs - 0.05, h: cs - 0.05, fill: { color: f }, line: { type: "none" }, objectName: "grid-cell" });
    });
  });
  [["Exact", HEX.accent1], ["Within one", HEX.accent4], ["Two or more off", HEX.accent5]].forEach(([t, f], i) => {
    const y = y0 + 4 * cs + 0.25 + i * 0.4;
    s.addShape(pres.ShapeType.rect, { x: x0, y: y + 0.06, w: 0.25, h: 0.25, fill: { color: f }, line: { type: "none" }, objectName: "legend-key" });
    textIn(s, t, { x: x0 + 0.4, y, w: 2.6, h: 0.36, size: 14, valign: "middle" });
  });
});

add("S28", "CONTENT", (s) => {
  bullets(s, ["Farag et al. (2018)", "Kipf & Welling (2017)", "Liu et al. (2023)", "Nadeem et al. (2019)",
    "Reimers & Gurevych (2019)", "Veličković et al. (2018)", "Wang et al. (2020)"], { x: MX, y: TOP + 0.05, w: 5.6, h: 4.4, size: 18, gap: 6 });
  bullets(s, ["NextWork projects, nextwork.ai", "all-MiniLM-L6-v2 model card (Apache 2.0)",
    "Graph layers are own implementations of the papers; no GNN library code copied"], { x: 6.7, y: TOP + 0.05, w: 6.03, h: 3.0, size: 18 });
  textIn(s, "Full references are in the notebook's References cell.", { x: 6.7, y: TOP + 3.2, w: 6.03, h: 0.5, size: 14, color: C.accent3, italic: true });
  card(s, { x: 6.7, y: 5.3, w: 6.03, h: 1.05, fill: HEX.accent5 });
  textIn(s, "Thank you. Questions go in the discussion thread.", { x: 6.95, y: 5.3, w: 5.6, h: 1.05, size: 20, bold: true, valign: "middle" });
});

require("./final_slides.js")({ add, SPEC, C, HEX, MX, CW, W, TOP, pres, bullets, card, textIn, box, arrow, line, node, image, table });

// pptxgenjs writes an <a:pPr> before every run of a multi-run paragraph; the ones after the first run
// are invalid and renderers apply their <a:buNone/>, dropping the bullet. Keep only the leading pPr.
async function stripRunPPr(file) {
  const JSZip = require("jszip");
  const zip = await JSZip.loadAsync(fs.readFileSync(file));
  for (const name of Object.keys(zip.files).filter((n) => /^ppt\/slides\/slide\d+\.xml$/.test(n))) {
    const xml = await zip.file(name).async("string");
    zip.file(name, xml.replace(/(<\/a:r>)<a:pPr\b[^>]*?(?:\/>|>.*?<\/a:pPr>)/g, "$1"));
  }
  fs.writeFileSync(file, await zip.generateAsync({ type: "nodebuffer", compression: "DEFLATE" }));
}

// Verified: parts/gnn/NOTES.md planted-signal table (real-text route). Backup slide, not narrated.
add("S15", "CONTENT", (s) => {
  bullets(s, ["Before the real labels: original projects vs copies with their steps shuffled",
    "Mean-pooled MLP: 0.50 on every seed, by construction (a shuffle does not change an average)",
    "Both order-aware models learn it; the GCN more weakly than the BiGRU",
    [{ b: "Limit: " }, SPEC.S15.bullets[3].replace(/^Limit: /, "")]], { x: MX, y: TOP + 0.1, w: 5.2, h: 4.6, size: 17 });
  const c = (t, hi) => ({ text: t, align: "center", bold: !!hi, color: hi ? HEX.accent1 : undefined });
  table(s, ["Model", "Seed 1", "Seed 2", "Seed 3"], [
    [{ text: "GCN", bold: true }, c("0.921"), c("0.868"), c("0.763")],
    [{ text: "BiGRU", bold: true }, c("0.974", 1), c("0.921", 1), c("0.842", 1)],
    [{ text: "Mean-pooled MLP", bold: true }, c("0.50"), c("0.50"), c("0.50")],
  ], { x: 6.3, y: TOP + 0.2, w: 6.43, colW: [2.43, 1.333, 1.333, 1.334], rowH: 0.7, size: 18 });
  textIn(s, "Accuracy at telling original from shuffled. Real text: 75 ordered step subsets of 3 published projects, 38 test graphs (test_planted_signal.py).",
    { x: 6.3, y: TOP + 3.15, w: 6.43, h: 0.9, size: 13, color: C.accent3, italic: true });
}, "Backup: can the models learn order at all?");

// ---------------------------------------------------------------- build
(async () => {
  const want = Object.keys(SPEC);
  S.sort((a, b) => want.indexOf(a.sid) - want.indexOf(b.sid));
  const have = S.map((x) => x.sid);
  if (want.join() !== have.join()) throw new Error("deck does not match the outline: " + have.join() + " vs " + want.join());
  let section = null;
  for (const x of S) {
    const spec = SPEC[x.sid];
    const sec = spec.section.replace(/\s*\(template slides? [^)]*\)$/, "");
    if (sec !== section) { section = sec; pres.addSection({ title: section }); }
    const slide = pres.addSlide({ masterName: x.layout, sectionTitle: section });
    const title = x.title === undefined ? spec.title : x.title;
    if (title) slide.addText(title, { placeholder: "title" });
    x.draw(slide);
    slide.addNotes(`${x.sid}. ${spec.title} (${spec.time})\n\n${spec.notes}`);
  }
  await pres.writeFile({ fileName: OUT });
  await stripRunPPr(OUT);
  await applyTheme(OUT, THEME);
  console.log("wrote " + OUT + " (" + S.length + " slides)");
})().catch((e) => { console.error(e.message); process.exit(1); });
