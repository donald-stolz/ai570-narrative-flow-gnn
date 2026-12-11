const fs = require("fs");
const path = require("path");
const {
  Document, Packer, Paragraph, TextRun, HeadingLevel, AlignmentType, ImageRun,
  Table, TableRow, TableCell, WidthType, ShadingType, BorderStyle, LevelFormat,
  PageBreak, TableOfContents, Footer, PageNumber, Header,
} = require("docx");

const FIG = path.join(__dirname, "..", "slides", "figures");
const OUT = process.argv[2];

const FONT = "Calibri";
const BODY = 23; // 11.5 pt

// --- inline markup: **bold**, *italic*, [[highlight]] ---
function runs(text, base = {}) {
  const out = [];
  const re = /(\*\*[^*]+\*\*|\*[^*]+\*|\[\[[^\]]+\]\])/g;
  let last = 0, m;
  while ((m = re.exec(text))) {
    if (m.index > last) out.push(new TextRun({ text: text.slice(last, m.index), ...base }));
    const t = m[0];
    if (t.startsWith("**")) out.push(new TextRun({ text: t.slice(2, -2), bold: true, ...base }));
    else if (t.startsWith("[[")) out.push(new TextRun({ text: t.slice(2, -2), highlight: "yellow", ...base }));
    else out.push(new TextRun({ text: t.slice(1, -1), italics: true, ...base }));
    last = m.index + t.length;
  }
  if (last < text.length) out.push(new TextRun({ text: text.slice(last), ...base }));
  return out;
}

const P = (t, opts = {}) => new Paragraph({ children: runs(t), spacing: { after: 140, line: 288 }, alignment: AlignmentType.JUSTIFIED, ...opts });
const H1 = (t) => new Paragraph({ heading: HeadingLevel.HEADING_1, children: [new TextRun(t)] });
const H2 = (t) => new Paragraph({ heading: HeadingLevel.HEADING_2, children: [new TextRun(t)] });
const B = (t, level = 0) => new Paragraph({ numbering: { reference: "bullets", level }, children: runs(t), spacing: { after: 80, line: 276 } });
const N = (t, ref = "num1") => new Paragraph({ numbering: { reference: ref, level: 0 }, children: runs(t), spacing: { after: 80, line: 276 } });
const PB = () => new Paragraph({ children: [new PageBreak()] });

let figNo = 0, tabNo = 0;
function FIGURE(file, widthIn, caption) {
  const buf = fs.readFileSync(path.join(FIG, file));
  // read PNG size
  const w = buf.readUInt32BE(16), h = buf.readUInt32BE(20);
  const wpx = widthIn * 96, hpx = Math.round((wpx * h) / w);
  figNo++;
  return [
    new Paragraph({ alignment: AlignmentType.CENTER, keepNext: true, spacing: { before: 120, after: 60 },
      children: [new ImageRun({ type: "png", data: buf, transformation: { width: wpx, height: hpx },
        altText: { title: `Figure ${figNo}`, description: caption, name: file } })] }),
    new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 200 },
      children: [new TextRun({ text: `Figure ${figNo}. `, bold: true, size: 20 }), ...runs(caption, { size: 20, italics: true })] }),
  ];
}

const border = { style: BorderStyle.SINGLE, size: 4, color: "A6A6A6" };
const borders = { top: border, bottom: border, left: border, right: border };
function TABLE(caption, header, rows, widths) {
  tabNo++;
  const total = widths.reduce((a, b) => a + b, 0);
  const cell = (t, w, head, i) => new TableCell({
    borders, width: { size: w, type: WidthType.DXA },
    shading: head ? { fill: "1F3864", type: ShadingType.CLEAR, color: "auto" } : (i % 2 ? { fill: "F2F2F2", type: ShadingType.CLEAR, color: "auto" } : undefined),
    margins: { top: 50, bottom: 50, left: 90, right: 90 },
    children: [new Paragraph({ children: runs(String(t), { size: 19, color: head ? "FFFFFF" : undefined, bold: head || undefined }) })],
  });
  return [
    new Paragraph({ keepNext: true, spacing: { before: 160, after: 60 },
      children: [new TextRun({ text: `Table ${tabNo}. `, bold: true, size: 20 }), ...runs(caption, { size: 20, italics: true })] }),
    new Table({
      width: { size: total, type: WidthType.DXA }, columnWidths: widths,
      rows: [
        new TableRow({ tableHeader: true, children: header.map((h, j) => cell(h, widths[j], true, 0)) }),
        ...rows.map((r, i) => new TableRow({ children: r.map((c, j) => cell(c, widths[j], false, i)) })),
      ],
    }),
    new Paragraph({ spacing: { after: 120 }, children: [] }),
  ];
}

// ---------------- CONTENT ----------------
const title = [
  new Paragraph({ spacing: { before: 2400, after: 200 }, alignment: AlignmentType.CENTER,
    children: [new TextRun({ text: "AI 570 – Deep Learning", size: 28, color: "595959" })] }),
  new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 120 },
    children: [new TextRun({ text: "Final Project Report", size: 28, color: "595959" })] }),
  new Paragraph({ alignment: AlignmentType.CENTER, spacing: { before: 600, after: 600 },
    border: { top: { style: BorderStyle.SINGLE, size: 8, color: "1F3864", space: 12 }, bottom: { style: BorderStyle.SINGLE, size: 8, color: "1F3864", space: 12 } },
    children: [new TextRun({ text: "Graph Neural Network Evaluator for Narrative Flow", bold: true, size: 48, color: "1F3864" })] }),
  new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 120 }, children: [new TextRun({ text: "Team 10", bold: true, size: 28 })] }),
  new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 60 }, children: [new TextRun({ text: "Donald Stolz", size: 26 })] }),
  new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 600 }, children: [new TextRun({ text: "Storm Stokes", size: 26 })] }),
  new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 60 }, children: [new TextRun({ text: "Instructor: Prof. Wenlei Bai", size: 24 })] }),
  new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 60 }, children: [new TextRun({ text: "Penn State World Campus · Fall 2026", size: 24 })] }),
  new Paragraph({ alignment: AlignmentType.CENTER, children: [new TextRun({ text: "December 11, 2026", size: 24 })] }),
  PB(),
  new Paragraph({ spacing: { after: 200 }, children: [new TextRun({ text: "Table of Contents", bold: true, size: 32, color: "1F3864" })] }),
  ...(process.env.NOTOC ? [] : [new TableOfContents("Table of Contents", { hyperlink: true, headingStyleRange: "1-2" })]),
  PB(),
];

const body = [
  H1("Abstract"),
  P("NextWork publishes hands-on technical projects written by its own staff and by community authors, and there are more of them than people can review. This project grades one part of a project's quality, its **narrative flow** (whether the intro, the steps and the conclusion connect into one clear story), on an A–D scale from the project's content JSON. Each project is turned into a graph: its sections are nodes with sentence-embedding features (all-MiniLM-L6-v2), and edges link consecutive sections, the intro and the conclusion, and non-adjacent sections with similar content. A graph convolutional network (GCN) and a graph attention network (GAT), both written as custom Keras layers, are compared with TF-IDF + logistic regression, a mean-pooled MLP and a bidirectional GRU, with 5-fold grouped cross-validation for model selection and one held-out test set. On 38 held-out projects the GAT chosen by cross-validation graded 73.7% of projects exactly right and 89.5% within one tier, short of the proposal's targets of 85% and 90%. All six models scored between 71.1% and 76.3%, and a reference that uses only the author type scored 71.1%, so the graph structure did not measurably help on this dataset of 188 labeled projects. The main lesson is about the labels: they were tied to who wrote a project, and a grader can only be as good as its grades."),

  H1("1. Introduction"),
  P("NextWork (https://nextwork.ai/) is a project-based learning platform. Learners build real things (an AI agent on Amazon Bedrock, a CI pipeline, a Kubernetes cluster) by following a project made of an intro, a sequence of numbered steps and a closing section. Projects come from two kinds of authors. NextWork's own writers produce hand-written projects that are reviewed before release, and community authors produce projects with an LLM-based project generator and then edit them. The catalogue has grown faster than anyone can review it by hand."),
  P("NextWork already has a written quality standard. One of its parts is narrative flow: a project promises the learner something in its intro, and every main step should build toward that promise, so that the promise is delivered by the last step. A project with good flow reads as one story; a project with poor flow has filler steps, work that is thrown away, steps in the wrong order, or a promise that is never kept. Today this is judged by a human reading the whole project, which takes time and does not scale to the community catalogue."),
  P("This project asks whether a deep learning model can do a first pass of that judgement automatically. Because flow is about how sections relate to one another, a project is naturally a graph of sections, and graph neural networks are designed to learn from exactly that kind of structure."),

  H1("2. Problem Statement"),
  P("**Input:** a NextWork project's content JSON. **Output:** a narrative-flow grade from A (best) to D (worst). This is a graph-level classification problem with four ordered classes."),
  P("The proposal set two targets for the final model: **85% exact accuracy** and **90% of predictions within one tier** of the true grade. Because the projects that need an editor are the weak ones, recall on C and D projects matters most. For that reason the results also report C/D recall and a secondary binary task, pass (A/B) versus flag (C/D)."),
  P("The research question the results answer is whether graph structure helps. The GNNs are compared with three models that see the same content with less structure: TF-IDF with logistic regression (vocabulary only), a mean-pooled MLP (section features, no order) and a bidirectional GRU (section order, but no graph edges)."),

  H1("3. Challenges"),
  H2("3.1 Business challenges"),
  P("There are more projects than reviewers. A grader that is wrong in a confident way is worse than none, because it would either hide weak projects or bury good ones. The tool therefore has to be judged on whether it catches weak projects, not only on overall accuracy."),
  H2("3.2 Data challenges"),
  P("No ready-made narrative-flow grades existed. The proposal planned about 400 hand labels, but grading a project carefully takes minutes, and hand labeling did not reach that number. The final dataset combines four label sources of different strength (Section 6.3), including one rule that covers more than half of the labeled projects. Large language models were tested as extra graders to label the rest, but they did not agree with human grades closely enough to be used."),
  H2("3.3 Modelling challenges"),
  P("The labeled dataset is small (188 projects) and imbalanced (119 A, 30 B, 13 C, 26 D), and the rare classes are the ones that matter most. Projects are long (median about 8,800 words) while the sentence encoder reads at most 256 word pieces at a time. Near-duplicate projects (for example, two versions of one project, or several projects generated from one outline) could leak between training and test sets if they are not grouped."),

  H1("4. Related Work"),
  P("Automated essay scoring and coherence modelling are the closest research areas. Their inputs are essays and news articles rather than technical tutorials, but the question (does this text hang together?) is the same."),
  P("**Nadeem et al. (2019)** studied discourse-aware neural models for automated essay scoring, including contextual embeddings and pre-training on discourse tasks. They found that these approaches can help, but also that simpler models can do as well or better when little labeled data is available. This project takes that warning seriously and keeps strong, simple baselines next to the graph models."),
  P("**Farag et al. (2018)** built a neural coherence model that scores how well neighbouring sentences connect, and combined it with an essay-scoring model. They tested it on essays that were grammatical but made incoherent on purpose. This project borrows the idea of a planted-order check: before training on real labels, the GNN code was tested on a synthetic task where shuffled step order had to be detected, so that the model was known to be able to see order at all."),
  P("**Liu et al. (2023)** used a graph convolutional network over document graphs to model structural similarities between documents for coherence assessment and essay scoring, and it outperformed non-graph baselines. This is the most direct precedent for using graph layers over a document's parts. Here, the nodes are whole tutorial sections rather than sentences, and the graph includes the intro-to-conclusion link that NextWork's rubric cares about."),
  P("**Kipf and Welling (2017)** introduced the GCN layer used here, a first-order approximation of spectral graph convolution, and **Veličković et al. (2018)** introduced graph attention, in which each node learns how much weight to give each neighbour. Both layers were implemented from the papers' equations as Keras layers. **Reimers and Gurevych (2019)** and **Wang et al. (2020)** describe Sentence-BERT and MiniLM, which together give the all-MiniLM-L6-v2 encoder used for node features."),
  P("**What is different here.** The inputs are hands-on technical projects with code, images, validation boxes and quizzes, not essays. Sections, not sentences, are the nodes. The dataset was collected for this project from NextWork and has not been used in any other published work."),

  H1("5. Importance and Impact"),
  P("**Business impact.** A reliable first-pass grader would let NextWork's editors spend their time on the projects most likely to need them, and let the platform promote its best community projects with more confidence. Even a screen that only ranks projects by risk saves review time, which is why the ROC AUC of the pass/flag task is reported alongside accuracy."),
  P("**Social and educational impact.** Learners who follow a project with poor flow waste time on steps that go nowhere and may give up. Better quality control on community-written content makes self-paced technical learning more reliable, especially for learners who cannot easily tell a weak tutorial from a strong one."),
  P("**Scientific interest.** Coherence models have mostly been studied on essays and news. Technical tutorials have a different structure (a promise, a build and a payoff) and mixed content types, so they are a useful new test of whether graph structure adds anything beyond the text itself. A clear negative result on that question is also informative."),

  H1("6. Data Collection"),
  H2("6.1 Source and context"),
  P("The data comes from the NextWork project database, queried read-only by Donald Stolz, who is a project writer at NextWork; use of the data in this course project was cleared with NextWork. The same projects are published at https://nextwork.ai/. The dataset has **450 projects**: 249 written by the NextWork team and 201 by community authors. 188 carry a grade and are used for training and testing; 262 are unlabeled."),
  H2("6.2 Snapshot of the data"),
  P("There is one record per project in `projects.jsonl` (in the dataset zip). Each record has an `id`, `title`, `url`, `version`, `author_type` (nextwork or community), a `group` used for duplicate control, the content JSON (`project`) and the `label`. The content JSON has an `intro`, an array of `steps`, a `secretMission`, a `missionAccomplished` and sometimes a `beforeYouGo` section. Each section holds an array of typed blocks (paragraph, heading, list, code, image, callout, validation, quiz and others), and steps, callouts and validation boxes nest further blocks inside them. The label is an object with a categorical `grade` (A–D), its `source` and the `evidence` behind it."),
  ...TABLE("Dataset summary (from the notebook's load and explore cells).",
    ["Quantity", "Value"],
    [
      ["Projects / labeled / unlabeled", "450 / 188 / 262"],
      ["Grade counts (labeled)", "A 119, B 30, C 13, D 26"],
      ["Author type (all projects)", "NextWork 249, community 201"],
      ["Author type (labeled)", "NextWork 161 (A 118, B 24, C 11, D 8); community 27 (A 1, B 6, C 2, D 18)"],
      ["Sections per project (min / median / max)", "7 / 10 / 17"],
      ["Words per project (min / median / max)", "2,317 / 8,800 / 31,309"],
      ["Split groups after duplicate control", "356 (370 before; 14 merged)"],
    ], [3600, 5760]),
  H2("6.3 Labels and the rubric"),
  P("Narrative flow is graded with one question: does the main path build the one thing the project promises? An **A** keeps the promise and every main step (except one setup step) builds toward it. A **B** keeps the promise with one kind of weak spot. A **C** keeps the promise, at least half the steps build toward it, and there are two or more kinds of weak spot. A **D** does not keep the promise in the main path, or fewer than half the steps build toward it. Weak spots include a second setup step, a filler step, work that is thrown away, a fix that waits behind an unrelated step, and broken step order."),
  ...TABLE("Label sources. The rubric and mappings are in data/LABELS.md in the dataset zip.",
    ["Source", "How the grade was made", "Count"],
    [
      ["don-review", "Donald Stolz's own grade against the rubric, given on a labeling page built for this project", "51"],
      ["human-blind-grade", "An existing blind human narrative-flow score (0–100) from NextWork's project review. A ≥ 85, B 78–84, C 70–77, D < 70", "11"],
      ["eval-full-nf-uncapped", "Share of narrative-flow rules passed in NextWork's automated evaluation, recent projects only. A ≥ 78%, B 72–77.9%, C 66–71.9%, D < 66%. Weaker than a human grade", "26"],
      ["v1-nextwork-rule", "Every project the NextWork team wrote for version 1 of the platform is A (hand-written and reviewed before release)", "100"],
      ["**Total labeled**", "", "**188**"],
    ], [2200, 6260, 900]),
  P("**Language-model labels were tested and rejected.** To label the 262 unlabeled projects, several large language models graded held-out human-labeled projects with the same rubric. Their exact agreement with the human grade stayed under 45% in every one of ten rounds, below the 61% we required, so no model-written grade is used."),
  H2("6.4 Exploratory analysis"),
  ...FIGURE("run/c11_0.png", 6.3, "Left: sections (nodes) per project. Right: cosine similarity between the embeddings of non-adjacent sections (15,400 pairs), with the three candidate similarity-edge thresholds 0.6, 0.7 and 0.8."),
  P("Three findings shaped the rest of the project. First, **grades depend on where a label comes from**: 100 of the 119 A grades come from the v1 rule and are all NextWork projects, while 18 of the 26 D grades are community projects. A model could score well by recognising who wrote a project without reading its flow, so the evaluation adds an \"author type only\" reference. Second, **projects are similar in shape**: 7 to 17 sections, median 10, so graphs are small and padding is cheap. Third, among non-adjacent section pairs the median cosine similarity is 0.56 and the 90th percentile is 0.75; a threshold of 0.6 links 40.5% of pairs, 0.7 links 17.9% and 0.8 links 3.7%, so the three thresholds give dense, medium and sparse graphs."),

  H1("7. Data Preprocessing"),
  P("All preprocessing is in the notebook's `graphs.py` module cell. There are no missing values in the sense of a tabular dataset; instead, some sections are absent from some projects (for example, not every project has a before-you-go section), which the graph representation handles naturally because a missing section is simply a missing node."),
  N("**Parse each project into sections.** The nodes are the intro, each step, the secret mission, the mission-accomplished section and the before-you-go section (when it has text), in reading order. The parser walks every nested block and collects the section's text and a count of each block type.", "num1"),
  N("**Embed each section.** Section text is encoded with the frozen pretrained sentence encoder all-MiniLM-L6-v2, which maps text to a 384-dimensional vector. The encoder truncates input longer than 256 word pieces, and most steps are longer, so each section is split into chunks of at most 250 word pieces, each chunk is embedded, and the chunk vectors are averaged and normalised. No text was truncated. Embeddings are cached in `embeddings.npz`.", "num1"),
  N("**Node features (398 per node):** the 384-d embedding, the section's relative position, a one-hot section type (5), the log word count and the log counts of seven block types. Word and block counts are right-skewed, so they are log-transformed, then standardised (mean 0, SD 1) with statistics from the fitting graphs only, per CV fold and for the final fit. The final statistics are saved with the model.", "num1"),
  N("**Edges:** consecutive sections (both directions), intro ↔ mission accomplished, a self-loop on every node, and a similarity edge between non-adjacent sections whose cosine similarity is at or above a threshold chosen by cross-validation.", "num1"),
  N("**Padding:** graphs are padded to the largest node count (17) with a node mask, so every model ignores the padding.", "num1"),
  N("**Duplicate control:** projects that share a group, a URL or a normalised title, or whose mean section embeddings have cosine similarity ≥ 0.95, are merged into one split group (14 merges, 370 → 356 groups), so near-copies never sit on both sides of a split.", "num1"),
  N("**Imbalance:** the grades are imbalanced, so every Keras model is trained with balanced class weights, and splits are stratified by grade. No data augmentation was used for the real labels; shuffled step order was used only as a synthetic test of the GNN code.", "num1"),
  ...FIGURE("graph_build-a-claude-video-research-agent_all.png", 6.0, "One project's section graph (Build a Claude Video Research Agent): sequence edges (grey) and intro–conclusion and similarity edges (orange dashed)."),
  ...TABLE("Edges per project for each graph variant.",
    ["Graph variant", "Non-adjacent pairs linked", "Edges per project"],
    [["Sequence only", "–", "9.6"], ["+ similarity ≥ 0.6", "40.5%", "23.4"], ["+ similarity ≥ 0.7", "17.9%", "15.6"], ["+ similarity ≥ 0.8", "3.7%", "10.6"]],
    [3400, 3200, 2760]),

  H1("8. Methodology"),
  H2("8.1 Overall process"),
  P("Content JSON → section graph → five models plus one ablation variant, trained on the same split → one evaluation on a held-out test set. A stratified, grouped 20% test set (38 projects: A 24, B 6, C 3, D 5) is held out once. The other 80% (150 projects) is used for 5-fold stratified group cross-validation (120 train / 30 validation per fold), which selects the similarity threshold and the GNN sizes by mean macro-F1. Each model is then refit and scored once on the test set."),
  H2("8.2 Models and why they were chosen"),
  P("The models form a ladder: each step up sees more of the project's structure. If the graph matters, the GNNs should beat the models below them."),
  B("**TF-IDF + logistic regression** (traditional machine learning floor): word and bigram TF-IDF over the whole project, then class-balanced logistic regression. It sees vocabulary, not structure."),
  B("**Mean-pooled MLP:** averages the node feature vectors over real nodes and classifies the average with a dense layer (51,588 parameters). It sees the same features as the GNN, but neither order nor edges."),
  B("**Bidirectional GRU:** reads the sections in order with a gated recurrent unit in both directions (178,692 parameters). It sees order, but not the intro ↔ conclusion link or the similarity edges."),
  B("**Graph convolutional network (GCN):** each layer replaces a node's representation with a degree-normalised average of its neighbours, transformed by a learned weight matrix: H′ = σ(D^−½ Â D^−½ H W), where Â is the adjacency with self-loops and D its degree matrix (Kipf & Welling, 2017). Two layers let information travel two hops. A masked mean-and-max readout turns node vectors into one project vector, and a dense softmax layer outputs P(A)…P(D). Best size 128-64 units (59,844 parameters)."),
  B("**Graph attention network (GAT):** like the GCN, but each node learns attention coefficients over its neighbours, normalised with a softmax, with several heads (Veličković et al., 2018). Two attention layers (4 heads of 32 units concatenated, then averaged), same readout (68,260 parameters). The attention weights can be drawn to show which sections the model relied on."),
  B("**Ablation:** the GCN with sequence edges only, to measure what the similarity edges add. No ensemble was used: with a few hundred projects, the comparison between single models is the result."),
  H2("8.3 Training choices"),
  P("**Type of network:** all Keras models use the functional API with three inputs (node features, adjacency, node mask). The `GraphConv` and `GraphAttention` layers are our own implementations of the papers' equations; no GNN library code was copied. **Cost function:** sparse categorical cross-entropy with balanced class weights. **Activations:** ReLU in the GCN and MLP hidden layers, ELU after the GAT layers with LeakyReLU (slope 0.2) inside the attention scoring, as in the GAT paper, and softmax at the output. **Initialisation:** Glorot uniform weights and zero biases, with `keras.utils.set_random_seed(42)` before each build. **Optimiser:** Adam, batch size 32. **Regularisation:** dropout of 0.3 (on inputs, hidden layers and, in the GAT, the attention coefficients), L2 weight decay of 1e-4 in the graph models, and early stopping (patience 15) on the loss of a grouped 15% stopping set, restoring the best weights. **Transfer learning:** the pretrained MiniLM sentence encoder is used frozen as a feature extractor."),
  H2("8.4 Validation strategy"),
  P("Hold-out plus cross-validation. Cross-validation on the training split chooses hyperparameters and the GNN variant; the test set is touched once. Inside each fold, Keras models train on 85% of the fold's training part and early-stop on the other 15% (grouped), then are scored on the untouched validation fold. Grouping uses the duplicate-control groups so near-copies never leak. Metrics are exact accuracy, within-one-tier accuracy, macro-F1, quadratic weighted kappa (QWK, which penalises a miss by two tiers more than a miss by one), per-grade recall and C/D recall. An **author type only** reference, which predicts the most common training grade for the project's author type without reading it, is reported as a row every model has to beat."),
  H2("8.5 Assumptions, constraints and software"),
  P("The main assumption is that the labels measure narrative flow consistently across sources; Sections 9.5 and 10.3 show that this did not hold well. The compute constraint was modest: the whole notebook runs top to bottom in about 12 minutes on the original workstation, and in under 3 minutes on an Apple-silicon Mac, with no GPU required. Software: Python 3.14, TensorFlow 2.22 with Keras 3, scikit-learn, pandas, NumPy, matplotlib, networkx and sentence-transformers (only needed to embed new projects)."),

  H1("9. Results and Interpretation"),
  H2("9.1 Model selection by cross-validation"),
  ...TABLE("5-fold cross-validation on the training split (mean ± SD over folds; 70 fits in 7.5 min).",
    ["Model", "Best config", "Macro-F1", "Accuracy", "QWK", "C/D recall"],
    [
      ["TF-IDF + LR", "C = 1.0", "0.47 ± 0.09", "0.71 ± 0.05", "0.62 ± 0.15", "0.62 ± 0.23"],
      ["MLP (mean-pool)", "–", "0.48 ± 0.06", "0.67 ± 0.05", "0.66 ± 0.05", "0.69 ± 0.27"],
      ["BiGRU (sequence)", "–", "0.44 ± 0.08", "0.66 ± 0.07", "0.66 ± 0.07", "0.73 ± 0.34"],
      ["GCN", "128-64, sim ≥ 0.7", "0.46 ± 0.11", "0.67 ± 0.07", "0.66 ± 0.10", "0.63 ± 0.28"],
      ["**GAT**", "32 × 4 heads, sim ≥ 0.6", "**0.47 ± 0.06**", "0.66 ± 0.05", "0.66 ± 0.04", "0.72 ± 0.21"],
      ["GCN (seq. edges)", "128-64", "0.44 ± 0.11", "0.65 ± 0.06", "0.64 ± 0.08", "0.66 ± 0.22"],
    ], [1750, 1810, 1450, 1450, 1450, 1450]),
  P("Cross-validation picked the GAT as the graph model (macro-F1 0.47 against 0.46 for the best GCN), and the mean-pooled MLP as the best baseline (0.48). All six models fall between 0.44 and 0.48 while the fold standard deviations are 0.06 to 0.11, so cross-validation does not separate the models."),
  H2("9.2 Test-set performance"),
  ...TABLE("Test set, 38 held-out projects, one split. The last row is a reference, not a model.",
    ["Model", "Acc.", "Within one", "Macro-F1", "QWK", "C/D recall", "ROC AUC"],
    [
      ["TF-IDF + LR", "0.763", "0.868", "0.463", "0.732", "0.375", "0.888"],
      ["MLP (mean-pool)", "0.711", "0.868", "0.420", "0.714", "0.375", "0.854"],
      ["BiGRU (sequence)", "0.711", "0.895", "0.427", "0.720", "0.375", "0.875"],
      ["GCN", "0.737", "0.868", "0.452", "0.720", "0.375", "0.875"],
      ["**GAT (saved model)**", "**0.737**", "**0.895**", "**0.466**", "**0.743**", "**0.375**", "**0.875**"],
      ["GCN (seq. edges)", "0.737", "0.921", "0.478", "0.765", "0.375", "0.888"],
      ["Author type only", "0.711", "0.842", "0.374", "0.524", "0.375", "0.671"],
    ], [2260, 1100, 1200, 1200, 1100, 1300, 1200]),
  ...FIGURE("run/c24_0.png", 6.0, "Test-set scores for every model and the author-type reference."),
  P("**The targets were not met.** The GAT grades 73.7% of test projects exactly right (target 85%) and 89.5% within one tier (target 90%, missed by one project in 38). Only the sequence-edges GCN passes 90% within one tier (92.1%). **The graph did not help.** All six models score between 71.1% and 76.3%, a difference of two test projects, and the highest is TF-IDF + LR. **Author type explains most of the accuracy.** The reference that predicts A for every NextWork project and D for every community project also reaches 71.1% with the same C/D recall. The models do add ordering information: their QWK is 0.71 to 0.77 against 0.52 for the reference, and their ROC AUC on the pass/flag task is 0.85 to 0.89 against 0.67."),
  H2("9.3 Per-grade results and confusion matrix"),
  ...FIGURE("run/c26_0.png", 3.8, "GAT confusion matrix on the test set (rows: true grade; columns: predicted grade)."),
  P("Recall per grade for the GAT is A 0.958, B 0.333, C 0.000 and D 0.600. No model recalls any of the 3 C test projects; the GAT grades all three as B. No C or D project is graded A, so the errors are mostly one tier off, which is why within-one accuracy is much higher than exact accuracy. The MLP's confusion matrix differs from the GAT's by a single B project."),
  ...FIGURE("run/c28_0.png", 3.8, "Pass (A/B) vs flag (C/D): ROC curves on the test set."),
  P("As a pass/flag screen every model flags 3 of the 8 C/D test projects (recall 0.375) at a precision of 0.43 to 0.50. The probabilities rank projects better than author type alone (AUC 0.85–0.89 against 0.67), so a lower decision threshold would catch more weak projects at the cost of more false flags."),
  H2("9.4 Ablation: do similarity edges help?"),
  ...TABLE("GCN (128-64) with and without similarity edges. The similarity arm's CV score is the mean over its three thresholds.",
    ["", "Sequence edges only", "With similarity edges"],
    [["CV macro-F1", "0.440 (SD 0.108)", "0.451 (SD 0.107)"], ["Test accuracy", "0.737", "0.737"], ["Test macro-F1", "0.478", "0.452"], ["Test C/D recall", "0.375", "0.375"]],
    [2800, 3280, 3280]),
  P("Similarity edges change CV macro-F1 by 0.011, about a tenth of the fold standard deviation, and test accuracy is unchanged. Linking sections that talk about the same thing gave no measurable gain."),
  H2("9.5 Results by label source"),
  ...TABLE("Test accuracy by label source (n = test projects in the group).",
    ["Label source", "n", "TF-IDF", "MLP", "BiGRU", "GCN", "GAT", "GCN seq.", "Author"],
    [
      ["v1-nextwork-rule (all A)", "23", "1.000", "1.000", "1.000", "1.000", "1.000", "1.000", "1.000"],
      ["don-review", "6", "0.833", "0.667", "0.500", "0.833", "0.667", "0.667", "0.500"],
      ["human-blind-grade", "3", "0.333", "0.000", "0.333", "0.000", "0.333", "0.333", "0.333"],
      ["eval-full-nf-uncapped", "6", "0.000", "0.000", "0.000", "0.000", "0.000", "0.000", "0.000"],
    ], [2320, 560, 880, 880, 880, 880, 880, 1000, 1080]),
  P("This table is the most important result. 23 of the 38 test projects are rule-A version 1 projects, and every model gets all 23 right. On the other 15 the GAT gets 5 right (33%). Only 9 test projects carry a human grade, and the GAT gets 5 of those right. Every model gets all 6 projects labeled by the automated evaluation wrong, which suggests those labels follow a different standard from the human grades. The headline accuracy therefore mostly reflects the rule and should not be read as agreement with human judgement."),
  H2("9.6 Bias–variance and overfitting"),
  ...FIGURE("run/c22_1.png", 6.0, "GAT training history. \"Validation\" is the 22-project early-stopping set."),
  P("The models are high-variance. On 128 training graphs the GAT's training accuracy rises to about 93% while accuracy on the early-stopping set stays near 64%, and the stopping-set loss is lowest near epoch 16 and rises after. Early stopping restores the best weights, but the gap shows the model memorises the training graphs. Ways to reduce variance are more labeled data (the most important), smaller hidden sizes, stronger dropout or weight decay, and fewer trainable inputs (for example, dropping block counts). Bias is also visible: no model learns grade C at all, which is a data problem (13 C projects in total) more than a capacity problem."),
  H2("9.7 Saved model and demonstration"),
  P("The GAT chosen by cross-validation is saved as `narrative_flow_gnn.keras` (68,260 parameters, 0.87 MB) with `narrative_flow_gnn_config.json`, which holds its configuration and the count-feature scaling. Reloading the file reproduces the test predictions. The notebook's demo cell loads the saved model, builds the graph of one project and prints its grade."),
  ...FIGURE("run/c34_0.png", 5.2, "Demo: AI Finance Agent with Amazon Bedrock, predicted A. Node shade shows attention received in the GAT."),
  P("On the test project *AI Finance Agent with Amazon Bedrock* (reference label A), the model predicts A with P(A) = 0.932, P(B) = 0.050, P(C) = 0.003 and P(D) = 0.015. Attention is highest on the intro, then steps 2 to 4 and mission accomplished, and lowest on step 1, the setup step. That fits how the rubric reads a project (the promise, the build, the payoff), but one example is an illustration, not evidence that the model learned the rubric."),

  H1("10. Discussion of Results"),
  H2("10.1 Usefulness"),
  P("As built, the model is not ready to grade projects on its own: it misses the targets, it never recognises a C, and much of its accuracy comes from the version 1 rule and from author type. It is still useful in two narrower ways. Its probabilities rank weak projects above strong ones better than author type does (AUC 0.875 against 0.671), so it could order a review queue. And the pipeline (JSON → section graph → saved model → grade with attention) is complete and reusable: with better labels it can be retrained without code changes."),
  H2("10.2 Practical implications"),
  P("For NextWork, the clearest implication is about data, not models. A fair test of a flow grader needs C and D projects written by NextWork authors and A and B projects written by community authors, graded by the same person with the same rubric. Without that, any model can score well by learning who wrote a project. The experiment also showed that automated evaluation scores and LLM grades are not yet a substitute for human grades on this task."),
  H2("10.3 Limitations"),
  B("**Label provenance.** 23 of 38 test labels are the v1 rule, 6 are the automated evaluation and only 9 are human grades."),
  B("**Confounding.** Grade and author type are linked; the author-only rule scored 71.1% exact accuracy."),
  B("**Grade C is not learned.** 13 C projects in total; all models missed all 3 in the test set."),
  B("**Small test set.** On 38 projects one prediction moves accuracy by 2.6 points, so the model ranking on the test set is not reliable."),
  B("**Overfitting.** Training accuracy near 93% against about 64% on the stopping set."),
  B("**Frozen, chunked encoder.** Long sections are embedded in averaged chunks, which keeps the whole text but blurs order inside a step."),
  B("**Run-to-run variation.** Re-running the full notebook on a different machine gave slightly different cross-validation means and selected the GCN instead of the GAT; the GAT's test row was identical. The model choice sits inside the noise."),
  H2("10.4 Future work"),
  B("Label more projects by hand, especially C and D projects from NextWork authors and A and B projects from community authors, with two graders to measure agreement."),
  B("Fine-tune the sentence encoder end to end, or use block-level graphs (one node per paragraph or code block) so the model can see flow inside a step."),
  B("Learn the edges instead of fixing them by a similarity threshold, or let attention choose among all section pairs."),
  B("Treat the grade as ordinal (for example, cumulative-link or CORAL outputs) so that a two-tier miss costs more than a one-tier miss in training, not only in QWK."),
  B("Tune the pass/flag threshold for higher C/D recall, since catching weak projects is the business goal."),

  H1("11. Feedback on the Project"),
  P("**What worked.** Applying the course methods to real technical tutorials made the project feel worthwhile. Building the graph layers from the papers' equations, rather than importing a library, forced a real understanding of how GCN and GAT layers pass messages, and the course template's structure kept the notebook, slides and report aligned."),
  P("**One suggestion.** Add an early checkpoint for the dataset and its labels, a few weeks before the final deadline. Most of the risk in this project was in the labels, and it only became fully visible when the final results came in. A short check-in on label counts, label sources and class balance would help teams find that kind of problem while there is still time to fix it."),

  PB(),
  H1("12. Individual Feedback: Donald Stolz"),
  P("[[Draft for Donald to review and edit before submission. Replace the highlighted note in the Collaboration paragraph with your own words.]]"),
  P("**Lessons learned.** The biggest lesson was that the labels decide the result more than the architecture does. I built two graph layers from their papers, three baselines and a careful grouped cross-validation, and all six models ended up within two test projects of each other and of a rule that only looks at who wrote the project. Adding the \"author type only\" reference row and the by-source table early was the most useful decision in the project, because without them the 73.7% headline would have looked like a model that reads flow. I also learned to report a negative result plainly instead of tuning toward the targets."),
  P("**Difficulties.** Labeling was the hardest part. The proposal planned about 400 hand-graded projects; careful grading took far longer than expected, and I ended with 51 of my own grades plus existing human and automated scores and the version 1 rule. I spent a lot of time trying to use large language models as graders for the rest, over ten rounds of rubric changes, and they never passed 45% exact agreement with human grades, so none of their labels were used. On the technical side, the sentence encoder's 256-token limit required chunking long steps, and re-running the notebook on a second machine showed that model selection can flip between the GCN and the GAT on small cross-validation differences."),
  P("**Collaboration.** [[Donald: describe how you and Storm Stokes divided the work and how the collaboration went, in your own words.]]"),

  H1("References"),
  ...[
    "Farag, Y., Yannakoudakis, H., & Briscoe, T. (2018). Neural automated essay scoring and coherence modeling for adversarially crafted input. *Proceedings of NAACL-HLT 2018*, 263–271. https://aclanthology.org/N18-1024/",
    "Kipf, T. N., & Welling, M. (2017). Semi-supervised classification with graph convolutional networks. *ICLR 2017*. https://arxiv.org/abs/1609.02907",
    "Liu, W., Fu, X., & Strube, M. (2023). Modeling structural similarities between documents for coherence assessment with graph convolutional networks. *Proceedings of ACL 2023*, 7792–7808. https://aclanthology.org/2023.acl-long.431/",
    "Nadeem, F., Nguyen, H., Liu, Y., & Ostendorf, M. (2019). Automated essay scoring with discourse-aware neural models. *Proceedings of the Fourteenth Workshop on Innovative Use of NLP for Building Educational Applications*, 484–493. https://aclanthology.org/W19-4450/",
    "Reimers, N., & Gurevych, I. (2019). Sentence-BERT: Sentence embeddings using Siamese BERT-networks. *EMNLP-IJCNLP 2019*. https://arxiv.org/abs/1908.10084",
    "Veličković, P., Cucurull, G., Casanova, A., Romero, A., Liò, P., & Bengio, Y. (2018). Graph attention networks. *ICLR 2018*. https://arxiv.org/abs/1710.10903",
    "Wang, W., Wei, F., Dong, L., Bao, H., Yang, N., & Zhou, M. (2020). MiniLM: Deep self-attention distillation for task-agnostic compression of pre-trained transformers. *NeurIPS 2020*. https://arxiv.org/abs/2002.10957",
    "NextWork. Projects. https://nextwork.ai/ (data collected December 2026).",
    "sentence-transformers. all-MiniLM-L6-v2 model card (Apache 2.0). https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2",
  ].map((t) => new Paragraph({ children: runs(t), spacing: { after: 120 }, indent: { left: 540, hanging: 540 } })),

  H1("Appendix A. Deliverables and How to Run the Code"),
  P("**Code zip** (`Donald Stolz-Storm Stokes-Code.zip`): the executed notebook with output cells, the saved model `narrative_flow_gnn.keras`, its configuration `narrative_flow_gnn_config.json` and `requirements.txt`. **Dataset zip** (`Donald Stolz-Storm Stokes-dataset.zip`): `data/projects.jsonl` (projects and labels), `data/embeddings.npz` (cached section embeddings) and `data/LABELS.md` (rubric and label sources)."),
  N("Unzip both zips into the same folder, so `data/projects.jsonl` sits beside the notebook.", "num2"),
  N("Create an environment and install the requirements: `python -m venv venv`, activate it, then `pip install -r requirements.txt`.", "num2"),
  N("Open the notebook in Jupyter and run all cells, or run it headless with `jupyter nbconvert --to notebook --execute \"Donald Stolz-Storm Stokes-Code.ipynb\"`.", "num2"),
  N("To grade a different project, set `DEMO_JSON` in the demo cell to the path of a NextWork content JSON. Projects not in `embeddings.npz` are embedded with sentence-transformers.", "num2"),
  P("**Code credits.** The graph layers are our own Keras implementations of the cited papers. Section embeddings use the pretrained all-MiniLM-L6-v2 model, frozen. TF-IDF, logistic regression, metrics and cross-validation splitters come from scikit-learn; graph drawing uses networkx. The notebook follows the course's code template."),
];

const doc = new Document({
  creator: "Donald Stolz",
  title: "Graph Neural Network Evaluator for Narrative Flow",

  styles: {
    default: { document: { run: { font: FONT, size: BODY } } },
    paragraphStyles: [
      { id: "Heading1", name: "Heading 1", basedOn: "Normal", next: "Normal", quickFormat: true,
        run: { font: FONT, size: 32, bold: true, color: "1F3864" },
        paragraph: { spacing: { before: 360, after: 160 }, keepNext: true, outlineLevel: 0 } },
      { id: "Heading2", name: "Heading 2", basedOn: "Normal", next: "Normal", quickFormat: true,
        run: { font: FONT, size: 26, bold: true, color: "2E5597" },
        paragraph: { spacing: { before: 240, after: 100 }, keepNext: true, outlineLevel: 1 } },
    ],
  },
  numbering: {
    config: [
      { reference: "bullets", levels: [{ level: 0, format: LevelFormat.BULLET, text: "•", alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 540, hanging: 270 } } } }] },
      { reference: "num1", levels: [{ level: 0, format: LevelFormat.DECIMAL, text: "%1.", alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 540, hanging: 360 } } } }] },
      { reference: "num2", levels: [{ level: 0, format: LevelFormat.DECIMAL, text: "%1.", alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 540, hanging: 360 } } } }] },
    ],
  },
  sections: [
    { properties: { page: { size: { width: 12240, height: 15840 }, margin: { top: 1440, bottom: 1440, left: 1440, right: 1440 } } },
      children: title },
    { properties: { page: { size: { width: 12240, height: 15840 }, margin: { top: 1440, bottom: 1440, left: 1440, right: 1440 }, pageNumbers: { start: 1 } } },
      headers: { default: new Header({ children: [new Paragraph({ alignment: AlignmentType.RIGHT, children: [new TextRun({ text: "Team 10 · Graph Neural Network Evaluator for Narrative Flow", size: 18, color: "808080" })] })] }) },
      footers: { default: new Footer({ children: [new Paragraph({ alignment: AlignmentType.CENTER, children: [new TextRun({ children: [PageNumber.CURRENT], size: 18, color: "808080" })] })] }) },
      children: body },
  ],
});

Packer.toBuffer(doc).then((b) => { fs.writeFileSync(OUT, b); console.log("wrote", OUT); });
