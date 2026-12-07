// Final-run slides (S6..S27). Every number is copied from RESULTS.md or data/LABELS.md (run of
// 2026-12-06), as the final OUTLINE.md quotes them. Loaded by build_deck.js.
module.exports = ({ add, SPEC, C, HEX, MX, CW, W, TOP, pres, bullets, card, textIn, box, arrow, line, node, image, table }) => {
  const split = (t) => { const k = t.indexOf(": "); return k > 0 ? [{ b: t.slice(0, k + 2) }, t.slice(k + 2)] : [t]; };
  const num = (t, o = {}) => ({ text: t, align: "center", ...o });
  // RESULTS.md "Test set": accuracy, within one, macro-F1, QWK, C/D recall.
  const TEST = [
    ["TF-IDF + LR", "0.763", "0.868", "0.463", "0.732", "0.375"],
    ["MLP (mean-pool)", "0.711", "0.868", "0.420", "0.714", "0.375"],
    ["BiGRU (sequence)", "0.711", "0.895", "0.427", "0.720", "0.375"],
    ["GCN", "0.737", "0.868", "0.452", "0.720", "0.375"],
    ["GAT (saved model)", "0.737", "0.895", "0.466", "0.743", "0.375"],
    ["GCN (seq. edges)", "0.737", "0.921", "0.478", "0.765", "0.375"],
    ["Author type only (reference, not a model)", "0.711", "0.842", "0.374", "0.524", "0.375"],
  ];

  add("S6", "CONTENT", (s) => {
    const b = SPEC.S6.bullets;
    bullets(s, [split(b[0]), b[1], b[2]], { x: MX, y: TOP + 0.05, w: CW, h: 2.0, size: 19, gap: 10 });
    // One bar, 450 projects: NextWork 249 | community 201; darker part = labeled (161, 27).
    const y = 4.0, h = 0.95, u = CW / 450;
    const seg = [["NextWork team", 249, 161, HEX.accent1, HEX.dk2], ["Community authors", 201, 27, HEX.accent5, HEX.accent2]];
    let x = MX;
    seg.forEach(([name, n, lab, light, dark], i) => {
      s.addShape(pres.ShapeType.rect, { x: x + lab * u, y, w: (n - lab) * u, h, fill: { color: i ? light : HEX.accent4 }, line: { color: HEX.lt1, width: 1 }, objectName: "bar-unlabeled" });
      s.addShape(pres.ShapeType.rect, { x, y, w: lab * u, h, fill: { color: dark }, line: { color: HEX.lt1, width: 1 }, objectName: "bar-labeled" });
      textIn(s, String(lab), { x, y, w: lab * u, h, size: 18, bold: true, color: C.background1, align: "center", valign: "middle" });
      textIn(s, `${name}: ${n}`, { x, y: y - 0.45, w: n * u, h: 0.4, size: 17, bold: true, align: "center" });
      textIn(s, `${n - lab} unlabeled`, { x: x + lab * u, y, w: (n - lab) * u, h, size: 16, color: C.text1, align: "center", valign: "middle" });
      x += n * u;
    });
    textIn(s, "450 projects. Dark segments are the 188 labeled projects (161 NextWork, 27 community); 262 are unlabeled.",
      { x: MX, y: y + h + 0.15, w: CW, h: 0.4, size: 14, color: C.accent3, italic: true });
  });

  add("S8", "CONTENT", (s) => {
    const mono = (t) => ({ text: t, bold: true });
    table(s, ["Label source", "How the grade was made", "Count"], [
      [mono("don-review"), "Don's own grade against the rubric. A: promise kept, every main step builds toward it. D: promise not kept, or fewer than half the steps build toward it", num("51")],
      [mono("human-blind-grade"), "An existing blind human score, 0 to 100. A ≥ 85, B 78–84, C 70–77, D < 70", num("11")],
      [mono("eval-full-nf-uncapped"), "Share of narrative-flow rules passed in NextWork's automated evaluation, recent projects only. A ≥ 78%, B 72–77.9%, C 66–71.9%, D < 66%. Weaker than a human grade", num("26")],
      [mono("v1-nextwork-rule"), "Every project the NextWork team wrote for version 1 of the platform is A (hand-written, reviewed before release)", num("100")],
      [{ text: "Total labeled", bold: true }, "", num("188", { bold: true })],
    ], { x: MX, y: TOP + 0.05, w: CW, colW: [2.9, 8.033, 1.2], rowH: [0.45, 0.8, 0.5, 0.8, 0.5, 0.42], size: 15 });
    card(s, { x: MX, y: 5.35, w: CW, h: 0.95, fill: HEX.accent5 });
    textIn(s, [{ b: "Not used: " }, "grades from large language models (agreement with human grades under 45% in every one of ten rounds, 61% required)"],
      { x: MX + 0.3, y: 5.35, w: CW - 0.6, h: 0.95, size: 17, valign: "middle" });
  });

  add("S9", "CONTENT", (s) => {
    const r = (name, a, b, c, d, t, bold) => [{ text: name, bold: true }, num(a), num(b), num(c), num(d), num(t, { bold: true })];
    table(s, ["Label source", "A", "B", "C", "D", "Total"], [
      r("v1-nextwork-rule", "100", "0", "0", "0", "100"),
      r("don-review", "12", "17", "3", "19", "51"),
      r("eval-full-nf-uncapped", "4", "8", "8", "6", "26"),
      r("human-blind-grade", "3", "5", "2", "1", "11"),
      r("All labeled", "119", "30", "13", "26", "188"),
    ], { x: MX, y: TOP + 0.05, w: 6.9, colW: [2.9, 0.8, 0.8, 0.8, 0.8, 0.8], rowH: 0.42, size: 15 });
    bullets(s, [
      "100 of the 188 labels are the version 1 rule, all A",
      [{ b: "Labeled NextWork: " }, "161 (A 118, B 24, C 11, D 8)"],
      [{ b: "Labeled community: " }, "27 (A 1, B 6, C 2, D 18)"],
      "Sections per project: min 7, median 10, max 17. Words per project: median 8,800",
    ], { x: MX, y: 4.25, w: 6.9, h: 2.2, size: 16, gap: 5 });
    const iw = 5.0, ih = iw * 350 / 486;
    image(s, "c11_0_left.png", { x: 7.73, y: TOP + 0.05, w: iw, h: ih,
      alt: "Histogram of sections (nodes) per project: most projects have 10 sections, range 7 to 17",
      caption: "Sections (nodes) per project, all 450 projects (notebook explore cell)" });
  });

  add("S11", "CONTENT", (s) => {
    const b = SPEC.S11.bullets;
    bullets(s, b.slice(0, 3), { x: MX, y: TOP + 0.02, w: 7.9, h: 2.2, size: 17, gap: 5 });
    const y = 3.85, h = 2.75, w1 = h * 580 / 360, w2 = h * 504 / 350;
    image(s, "run/c11_1.png", { x: MX, y, w: w1, h, alt: "One project's graph: sequence edges solid grey, intro-conclusion and similarity edges dashed orange",
      caption: "One project's graph" });
    image(s, "c11_0_right.png", { x: MX + w1 + 0.15, y, w: w2, h, alt: "Histogram of cosine similarity between non-adjacent sections, with lines at 0.6, 0.7 and 0.8",
      caption: "Cosine, 15,400 non-adjacent pairs" });
    const tx = 8.9, tw = MX + CW - tx, ty = TOP + 0.02;
    table(s, ["Edges", "Pairs ≥", "Edges / project"], [
      ["Sequence only", num("–"), num("9.6")],
      ["+ sim. ≥ 0.6", num("40.5%"), num("23.4")],
      ["+ sim. ≥ 0.7", num("17.9%"), num("15.6")],
      ["+ sim. ≥ 0.8", num("3.7%"), num("10.6")],
    ], { x: tx, y: ty, w: tw, colW: [tw - 2.0, 0.9, 1.1], rowH: 0.4, size: 14 });
    textIn(s, "Non-adjacent pairs: median cosine 0.56, 90th percentile 0.75",
      { x: MX + w1 + w2 + 0.4, y: y + 0.3, w: MX + CW - (MX + w1 + w2 + 0.4), h: 1.2, size: 14, color: C.accent3, italic: true });
  });

  add("S14", "CONTENT", (s) => {
    bullets(s, SPEC.S14.bullets.map(split), { x: MX, y: TOP + 0.02, w: 6.4, h: 4.9, size: 15, gap: 6 });
    const x = 7.35, w = 5.38;
    textIn(s, "188 labeled projects", { x, y: TOP + 0.05, w, h: 0.35, size: 14, color: C.accent3 });
    const wt = w * 150 / 188;
    box(s, "Train + CV 150", { x, y: TOP + 0.4, w: wt - 0.05, h: 0.7, size: 15, bold: true, fill: HEX.accent1, color: C.background1 });
    box(s, "Test 38", { x: x + wt, y: TOP + 0.4, w: w - wt, h: 0.7, size: 14, bold: true, fill: HEX.accent2, color: C.background1 });
    textIn(s, "5-fold stratified group CV on the 150: 120 train / 30 validation", { x, y: TOP + 1.3, w, h: 0.55, size: 14, color: C.accent3 });
    const fw = wt / 5;
    for (let i = 0; i < 5; i++) box(s, "Fold " + (i + 1), { x: x + i * fw, y: TOP + 1.85, w: fw - 0.06, h: 0.6, size: 14, fill: i === 4 ? HEX.accent4 : HEX.lt2 });
    textIn(s, "Final refit on the 150", { x, y: TOP + 2.75, w, h: 0.35, size: 14, color: C.accent3 });
    const wf = wt * 128 / 150;
    box(s, "Fit 128", { x, y: TOP + 3.1, w: wf - 0.05, h: 0.6, size: 15, fill: HEX.lt2 });
    box(s, "Stop 22", { x: x + wf, y: TOP + 3.1, w: wt - wf - 0.05, h: 0.6, size: 14, fill: HEX.accent4 });
    textIn(s, "Test A 24, B 6, C 3, D 5. Groups: 356 after duplicate control.", { x, y: TOP + 3.95, w, h: 0.6, size: 14, color: C.accent3, italic: true });
  });

  add("S17", "CONTENT", (s) => {
    const hi = (t, on) => ({ text: t, bold: on, align: "center" });
    const rows = [
      ["TF-IDF + LR", "C=1.0", "0.47 ± 0.09", "0.71 ± 0.05", "0.62 ± 0.15", "0.62 ± 0.23"],
      ["MLP (mean-pool)", "n/a", "0.48 ± 0.06", "0.67 ± 0.05", "0.66 ± 0.05", "0.69 ± 0.27"],
      ["BiGRU (sequence)", "n/a", "0.44 ± 0.08", "0.66 ± 0.07", "0.66 ± 0.07", "0.73 ± 0.34"],
      ["GCN", "128-64 units, similarity ≥ 0.7", "0.46 ± 0.11", "0.67 ± 0.07", "0.66 ± 0.10", "0.63 ± 0.28"],
      ["GAT", "32 units × 4 heads, similarity ≥ 0.6", "0.47 ± 0.06", "0.66 ± 0.05", "0.66 ± 0.04", "0.72 ± 0.21"],
      ["GCN (seq. edges)", "128-64 units", "0.44 ± 0.11", "0.65 ± 0.06", "0.64 ± 0.08", "0.66 ± 0.22"],
    ].map((r) => { const on = r[0] === "GAT" || r[0].startsWith("MLP");
      return [{ text: r[0], bold: true, color: on ? HEX.accent1 : undefined }, { text: r[1] }, hi(r[2], on), hi(r[3]), hi(r[4]), hi(r[5])]; });
    table(s, ["Model", "Best config", "CV macro-F1", "CV accuracy", "CV QWK", "CV C/D recall"], rows,
      { x: MX, y: TOP + 0.05, w: CW, colW: [2.5, 3.733, 1.5, 1.5, 1.4, 1.5], rowH: 0.46, size: 15 });
    bullets(s, [
      "Means span 0.44 to 0.48, fold SDs 0.06 to 0.11: the differences are inside the spread",
      [{ b: "Chosen GNN: " }, "GAT (0.47 vs GCN 0.46). ", { b: "Best baseline: " }, "MLP (0.48)"],
    ], { x: MX, y: 4.95, w: CW, h: 1.2, size: 17, gap: 6 });
    textIn(s, "5-fold stratified group CV on the 150 training projects; mean ± SD over folds.", { x: MX, y: 6.15, w: CW, h: 0.3, size: 13, color: C.accent3, italic: true });
  });

  add("S18", "CONTENT", (s) => {
    const rows = TEST.map((r) => { const gat = r[0].startsWith("GAT"), ref = r[0].startsWith("Author");
      return [{ text: r[0], bold: true, color: gat ? HEX.accent1 : ref ? HEX.accent3 : undefined }, ...r.slice(1).map((v) => num(v, { bold: gat, color: ref ? HEX.accent3 : undefined }))]; });
    table(s, ["Model", "Acc.", "Within one", "Macro-F1", "QWK", "C/D recall"], rows,
      { x: MX, y: TOP + 0.02, w: 5.75, hsize: 13, colW: [2.05, 0.74, 0.74, 0.74, 0.74, 0.74], rowH: [0.55, 0.36, 0.36, 0.36, 0.36, 0.36, 0.36, 0.55], size: 14 });
    // c24_0.png (790 x 445 px): value v sits at pixel row 320 - 275 v; Accuracy bars span px 93-199, Within one 229-336.
    const ix = 6.55, iw = MX + CW - ix, sc = iw / 790, ih = 445 * sc, iy = TOP + 0.02;
    image(s, "run/c24_0.png", { x: ix, y: iy, w: iw, h: ih, alt: "Grouped bars: accuracy, within one grade, macro-F1, QWK and C/D recall for the six models and the author-type reference, with the 85% and 90% targets marked" });
    [[0.85, 93, 199, "85%"], [0.90, 229, 336, "90%"]].forEach(([v, a, z, lab]) => {
      const yy = iy + (320 - 275 * v) * sc;
      s.addShape(pres.ShapeType.line, { x: ix + (a - 6) * sc, y: yy, w: (z - a + 12) * sc, h: 0.001, line: { color: "C0392B", width: 2, dashType: "dash" }, objectName: "target-line" });
      textIn(s, lab + " target", { x: ix + (a - 6) * sc, y: yy - 0.27, w: (z - a + 12) * sc, h: 0.25, size: 11, bold: true, color: "C0392B", align: "center" });
    });
    const b = SPEC.S18.bullets;
    bullets(s, [b[1], b[2], b[3], b[4]].map(split), { x: MX, y: 5.3, w: CW, h: 1.3, size: 15, gap: 2 });
  });

  add("S19", "CONTENT", (s) => {
    const h = 3.65, w = h * 528 / 450;
    image(s, "run/c26_0.png", { x: MX, y: TOP + 0.02, w, h, alt: "GAT test confusion matrix: rows true grade, columns predicted", caption: "GAT (saved model)" });
    image(s, "run/c26_1.png", { x: MX + w + 0.2, y: TOP + 0.02, w, h, alt: "MLP test confusion matrix: rows true grade, columns predicted", caption: "MLP (best baseline on CV)" });
    const x = MX + 2 * w + 0.5;
    bullets(s, SPEC.S19.bullets.map(split), { x, y: TOP + 0.05, w: MX + CW - x, h: 4.9, size: 15, gap: 8 });
  });

  add("S20", "CONTENT", (s) => {
    table(s, ["GCN 128-64", "Sequence edges only", "With similarity edges"], [
      [{ text: "CV macro-F1", bold: true }, num("0.440 (SD 0.108)"), num("0.451 (SD 0.107)")],
      [{ text: "Test accuracy", bold: true }, num("0.737"), num("0.737")],
      [{ text: "Test macro-F1", bold: true }, num("0.478"), num("0.452")],
      [{ text: "Test C/D recall", bold: true }, num("0.375"), num("0.375")],
    ], { x: MX, y: TOP + 0.02, w: 7.4, colW: [2.2, 2.6, 2.6], rowH: 0.4, size: 15 });
    const b = SPEC.S20.bullets;
    bullets(s, [b[1], b[2], b[3], b[4]].map(split), { x: MX, y: 3.75, w: 7.4, h: 2.75, size: 15, gap: 6 });
    const h = 4.45, w = h * 481 / 490;
    image(s, "run/c28_0.png", { x: MX + CW - w, y: TOP + 0.02, w, h, alt: "ROC curves for pass (A/B) vs flag (C/D) on the test set" });
  });

  add("S21", "CONTENT", (s) => {
    const R = [
      ["v1-nextwork-rule (all A)", "23", "1.000", "1.000", "1.000", "1.000", "1.000", "1.000", "1.000"],
      ["don-review", "6", "0.833", "0.667", "0.500", "0.833", "0.667", "0.667", "0.500"],
      ["human-blind-grade", "3", "0.333", "0.000", "0.333", "0.000", "0.333", "0.333", "0.333"],
      ["eval-full-nf-uncapped", "6", "0.000", "0.000", "0.000", "0.000", "0.000", "0.000", "0.000"],
    ].map((r) => [{ text: r[0], bold: true }, ...r.slice(1).map((v, i) => num(v, { bold: i === 5, color: i === 5 ? HEX.accent1 : undefined }))]);
    table(s, ["Test accuracy by label source", "n", "TF-IDF + LR", "MLP", "BiGRU", "GCN", "GAT", "GCN (seq.)", "Author type only"], R,
      { x: MX, y: TOP + 0.02, w: CW, colW: [3.0, 0.55, 1.25, 1.1, 1.1, 1.1, 1.1, 1.25, 1.683], rowH: [0.55, 0.38, 0.38, 0.38, 0.38], size: 14 });
    const b = SPEC.S21.bullets;
    bullets(s, [b[1], b[2], b[3], b[4], b[5]], { x: MX, y: 3.85, w: CW, h: 2.6, size: 15, gap: 4 });
  });

  add("S22", "CONTENT", (s) => {
    const cards = [
      ["Code zip", ["Notebook in the course template's order, run top to bottom (12 min 16 s)", "narrative_flow_gnn.keras + narrative_flow_gnn_config.json"]],
      ["Dataset zip", ["data/projects.jsonl", "data/embeddings.npz", "data/LABELS.md"]],
      ["Saved model", ["GAT, 68,260 parameters, 0.87 MB", "The reloaded model reproduces the test predictions"]],
    ];
    const cw = (CW - 0.6) / 3;
    cards.forEach(([t, items], i) => {
      const x = MX + i * (cw + 0.3);
      card(s, { x, y: TOP + 0.05, w: cw, h: 2.55 });
      textIn(s, t, { x: x + 0.25, y: TOP + 0.2, w: cw - 0.5, h: 0.45, size: 19, bold: true, color: i === 2 ? C.accent2 : C.accent1 });
      bullets(s, items, { x: x + 0.25, y: TOP + 0.75, w: cw - 0.5, h: 1.75, size: 15, gap: 4 });
    });
    const steps = ["Parse projects", "Embed sections", "Build graphs", "Cross-validate", "Evaluate 5 models + ablation", "Save the chosen GNN"];
    const bw = 1.75, gap = (CW - 6 * bw) / 5, y = 4.55;
    steps.forEach((t, i) => {
      const x = MX + i * (bw + gap);
      box(s, t, { x, y, w: bw, h: 1.0, size: 15, bold: i === 5, fill: i === 5 ? HEX.accent2 : HEX.lt2, color: i === 5 ? C.background1 : C.text1 });
      if (i < 5) arrow(s, x + bw + 0.03, y + 0.5, x + bw + gap - 0.03, y + 0.5);
    });
  });

  add("S23", "CONTENT", (s) => {
    const iw = 6.2, ih = iw * 375 / 572;
    image(s, "run/c34_0.png", { x: MX, y: TOP + 0.02, w: iw, h: ih,
      alt: "Demo project's section graph, nodes shaded by attention received; predicted A",
      caption: "Node shade = attention received (GAT). An indication, not an exact attribution." });
    const x = MX + iw + 0.4, w = MX + CW - x;
    textIn(s, "AI Finance Agent with Amazon Bedrock", { x, y: TOP + 0.05, w, h: 0.75, size: 19, bold: true });
    textIn(s, "Test-set project, true label A", { x, y: TOP + 0.8, w, h: 0.35, size: 15, color: C.accent3 });
    const P = [["A", 0.932], ["B", 0.050], ["C", 0.003], ["D", 0.015]], bx = x + 0.45, bmax = w - 1.55;
    textIn(s, "Predicted A", { x, y: TOP + 1.3, w, h: 0.4, size: 18, bold: true, color: C.accent1 });
    P.forEach(([g, p], i) => {
      const yy = TOP + 1.85 + i * 0.5;
      textIn(s, g, { x, y: yy, w: 0.35, h: 0.38, size: 16, bold: true, valign: "middle" });
      s.addShape(pres.ShapeType.rect, { x: bx, y: yy + 0.04, w: Math.max(0.03, p * bmax), h: 0.3, fill: { color: i ? HEX.accent4 : HEX.accent1 }, line: { type: "none" }, objectName: "prob-bar" });
      textIn(s, p.toFixed(3), { x: bx + Math.max(0.03, p * bmax) + 0.08, y: yy, w: 0.9, h: 0.38, size: 15, valign: "middle" });
    });
    textIn(s, "Attention: highest on the intro, then steps 2 to 4 and mission accomplished; lowest on step 1",
      { x, y: TOP + 3.95, w, h: 0.9, size: 15 });
    textIn(s, "Live in the notebook: open it, load the saved GAT, grade this project.", { x, y: TOP + 4.9, w, h: 0.7, size: 15, color: C.accent3, italic: true });
  });

  add("S24", "CONTENT", (s) => {
    const items = [
      [{ b: "Test set is not pure human ground truth: " }, "23 of 38 labels are the v1 rule, 6 the automated evaluation, 9 human grades"],
      [{ b: "Grade and author type are confounded: " }, "the reference row matches every model on accuracy"],
      [{ b: "One rule dominates: " }, "100 of 188 labels (53%) are the v1 rule, all A"],
      [{ b: "C is not learned: " }, "13 C projects in total, 0 of 3 recalled on test"],
      [{ b: "Overfitting: " }, "GAT training accuracy about 93%, stopping-set accuracy near 64%, stopping-set loss lowest near epoch 16 (128 training graphs)"],
      [{ b: "Small test set: " }, "38 projects, so one project is 2.6 points of accuracy"],
      [{ b: "No language-model labels: " }, "they could not label the 262 unlabeled projects to the required agreement"],
    ];
    bullets(s, items, { x: MX, y: TOP + 0.02, w: 5.6, h: 5.0, size: 15, gap: 5 });
    const x = 6.45, iw = MX + CW - x, ih = iw * 378 / 797;
    image(s, "run/c22_1.png", { x, y: TOP + 0.5, w: iw, h: ih, alt: "GAT training history: training loss falls and accuracy rises to about 93%; validation (stopping-set) loss is lowest near epoch 16, accuracy near 64%",
      caption: "GAT training history. “Validation” is the 22-project early-stopping set." });
  });

  add("S25", "CONTENT", (s) => {
    const b = SPEC.S25.bullets;
    const cw = (CW - 0.6) / 3;
    b.forEach((t, i) => {
      const x = MX + i * (cw + 0.3);
      card(s, { x, y: TOP + 0.3, w: cw, h: 3.8 });
      node(s, x + cw / 2, TOP + 1.1, 0.8, { label: i + 1, size: 22, fill: i ? HEX.accent1 : HEX.accent2 });
      textIn(s, t, { x: x + 0.3, y: TOP + 1.8, w: cw - 0.6, h: 2.2, size: 18, align: "center" });
    });
  });

  add("S26", "CONTENT", (s) => {
    // The TODO-Don line stays in the speaker notes only.
    const items = SPEC.S26.bullets.filter((t) => !t.includes("TODO-Don")).map((t) => {
      const m = t.match(/^(.*?) \((.*)\)$/) || t.match(/^(.*?): (.*)$/);
      return m ? [{ b: m[1] }, "\n" + m[2].charAt(0).toUpperCase() + m[2].slice(1)] : [{ b: t }];
    });
    items.forEach((it, i) => {
      const y = TOP + 0.05 + i * 1.18;
      card(s, { x: MX, y, w: CW, h: 1.02 });
      node(s, MX + 0.5, y + 0.51, 0.6, { label: i + 1, size: 18, fill: i % 2 ? HEX.accent2 : HEX.accent1 });
      textIn(s, it, { x: MX + 1.1, y, w: CW - 1.4, h: 1.02, size: 18, valign: "middle" });
    });
  });

  add("S26a", "CONTENT", (s) => {
    // Don's own words go in the notes (TODO-Don there); the slide face carries only the two prompts.
    const cw = (CW - 0.4) / 2;
    [["What worked", 0], ["One suggestion", 1]].forEach(([head, i]) => {
      const x = MX + i * (cw + 0.4);
      card(s, { x, y: TOP + 0.3, w: cw, h: 3.6 });
      node(s, x + cw / 2, TOP + 1.4, 1.0, { label: i + 1, size: 26, fill: i ? HEX.accent2 : HEX.accent1 });
      textIn(s, head, { x: x + 0.3, y: TOP + 2.3, w: cw - 0.6, h: 0.7, size: 26, bold: true, align: "center", valign: "middle" });
    });
  });

  add("S27", "CONTENT", (s) => {
    const b = SPEC.S27.bullets;
    textIn(s, split(b[0]), { x: MX, y: TOP + 0.05, w: CW, h: 0.75, size: 19 });
    [["73.7%", "exact (target 85%)"], ["89.5%", "within one tier (target 90%)"], ["3 of 8", "C/D test projects caught; 0 of 3 C"]].forEach(([n, l], i) => {
      const cw = (CW - 0.6) / 3, x = MX + i * (cw + 0.3), y = 2.45;
      card(s, { x, y, w: cw, h: 1.65 });
      textIn(s, n, { x, y: y + 0.1, w: cw, h: 0.85, size: 40, bold: true, color: i === 2 ? C.accent2 : C.accent1, align: "center", valign: "middle" });
      textIn(s, l, { x: x + 0.2, y: y + 0.98, w: cw - 0.4, h: 0.55, size: 16, align: "center" });
    });
    textIn(s, "GAT on 38 held-out projects. No better than the simpler models: graph structure did not measurably help on this dataset.",
      { x: MX, y: 4.3, w: CW, h: 0.8, size: 18 });
    card(s, { x: MX, y: 5.25, w: CW, h: 0.95, fill: HEX.accent5 });
    textIn(s, [{ b: b[4] }], { x: MX + 0.3, y: 5.25, w: CW - 0.6, h: 0.95, size: 19, valign: "middle" });
  });
};
