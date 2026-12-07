# AI 570 final project video: outline

**Graph Neural Network Evaluator for Narrative Flow.** Team 10. Presenters: Donald Stolz, Storm Stokes.
About 25 minutes, recorded on Zoom or Kaltura, 16:9. Due Sun Dec 6, 11:59 PM Eastern.

Final, 2026-12-06. Written from the executed run. Every number is from `brief/RESULTS.md`,
`brief/LABELS.md`, or the sourced table in `notes/NOTES.md`. No placeholder is left except two
`TODO-Don` passages (S26, S26a), which are Don's own words.

## How to read this file

- Slide ids are the contract with the slide deck. SCRIPT.md is keyed to the same ids. No id
  changed in the final version. Narrated order: S1 S2 S3 S4 S5 S5a S5b S6 S7 S8 S9 S10 S11 S12 S13
  S14 S17 S18 S19 S20 S21 S22 S23 S24 S25 S26 S26a S27 S28, then backup S11a, S15, S16.
- Figures named `cNN_N.png` are notebook outputs in `/Users/don/ai570-video/brief/figures/`.
- Tables on slides copy the rows of RESULTS.md exactly. Wherever the test table appears, it
  carries the row "Author type only (reference, not a model)".

## Section order

The order follows the instructor's 17-slide template (`brief/slides-template-order.txt`). Every
template slide and every write-up heading (`brief/writeup-template-headings.txt`) has a slide with
a recognisable title.

| Template slide | Slides here | Write-up heading covered |
|---|---|---|
| 1 Title | S1 | |
| 2 "2 min to convince the audience" | S2 | Introduction |
| 3 Context and Introduction | S3 | Introduction |
| 4 Problem and Challenges | S4 | Problem Statement, Challenges |
| 5 Related solutions / State of Art | S5 | Related Works |
| 6 Overview of Solution / Contributions | S5a, S5b | Importance and Impacts (S5b) |
| 7 Data Collecting | S6, S7, S8, S9 | Data Collection |
| 8 Data Preprocessing | S10, S11 (S11a in backup) | Data Preprocessing |
| 9 Methodology | S12 | Methodology |
| 10 Models selection and parameters | S13 | Methodology |
| 11 Network Training - validation - testing | S14 (S16 in backup) | Methodology |
| 12 Evaluations - Performance - comparing baseline models | S17, S18, S19, S20 | Results and Interpretation |
| 13 Outcomes / finding | S21 | Discussion of Results |
| (no template slot; the Project Guidelines ask what the code does) | S22 | |
| 16 Demo ! | S23 | |
| 14 Lessons learned and Perspectives | S24, S25, S26, S26a | Discussion of Results (limits, future work), Your Feedback (S26a) |
| (closing) | S27 | |
| 15 Bibliographical References | S28 | References |
| 17 Backup slides | S11a, S15, S16 | |

**One deliberate difference: the demo.** The template puts the demo after the references. Here it
stays after the outcomes and before the lessons (S23). Reasons: the limitations and lessons refer
to what the audience has just seen the model do, and a recorded talk ends more clearly on the
conclusion and references than on a notebook. Moving it to the template position is a block move
(S22 and S23 go after S28) and changes two transition lines in SCRIPT.md (the first line of S22
and the first line of S24). Reasoning is also in NOTES.md.

## Changes in the final version

| Slide | Change |
|---|---|
| All | Every `[RESULT]`, SWAP, on-hold and `[CHECK]` marker is replaced by a value or deleted. |
| S3 | Bullets now state the rubric question from LABELS.md. |
| S6 | Rewritten: 450 projects, 249 NextWork and 201 community. The "two pulls", the 192-project catalogue count and "NextWork-authored only" are deleted. |
| S8 | Rewritten: four label sources with counts and cut points. The generator first-generation source is deleted everywhere. Large language model labels: tested, not used. |
| S9 | Real counts. Figure is `c11_0.png` plus a grade-by-source table. |
| S11 | Similarity figures added as a caption. Figure `c11_1.png` (example graph) and the right panel of `c11_0.png`. |
| S12 | Still five models. One bullet names the two extra table rows (ablation, author-type reference). |
| S13 | Dropout and L2 values deleted (not in RESULTS.md). Chosen sizes and thresholds added. |
| S14 | Real split sizes. The "nine generator runs" example is deleted. The pointer to backup S15 is no longer spoken. |
| S17 to S21 | Real tables and findings. S21 adds the human-graded subset (9 of 38). S18 and S20 and S21 carry the author-type reference row. S21 title is now the finding. |
| S22 | Saved model is the GAT. |
| S23 | GAT branch only. Demo project and values filled in. |
| S24 | The issues from RESULTS.md "Issues seen" (0 to 6; 0 and 2 are spoken as one). Figure `c22_1.png` (GAT training history). |
| S25 | "Add community projects" deleted (they are in the dataset). New first bullet on breaking the grade and author tie. |
| S26 | Four lessons from the results. The capped-score, checks-only correlation and chunking lessons are no longer on the slide. `TODO-Don` line kept with a suggested draft. |
| S26a | `TODO-Don` kept with a suggested draft. |
| S27 | Headline from RESULTS.md. |

## Time budget

Times are computed from the word count of SCRIPT.md at 140 words a minute, rounded to 5 seconds.

| # | Section (template name) | Slides | Time | Running total |
|---|---|---|---|---|
| 1 | Title and the two-minute pitch | S1-S2 | 1:15 | 1:15 |
| 2 | Context, problem and challenges | S3-S4 | 1:25 | 2:40 |
| 3 | Related work and state of the art | S5 | 0:55 | 3:35 |
| 4 | Overview of solution, contributions, importance | S5a-S5b | 1:00 | 4:35 |
| 5 | Data collecting | S6-S9 | 3:05 | 7:40 |
| 6 | Data preprocessing | S10-S11 | 1:50 | 9:30 |
| 7 | Methodology, model selection and parameters | S12-S13 | 1:55 | 11:25 |
| 8 | Network training, validation and testing | S14 | 1:05 | 12:30 |
| 9 | Evaluations and performance | S17-S20 | 4:00 | 16:30 |
| 10 | Outcomes and findings | S21 | 1:15 | 17:45 |
| 11 | What the code does | S22 | 0:30 | 18:15 |
| 12 | Demo | S23 | 3:20 | 21:35 |
| 13 | Lessons learned and perspectives | S24-S26a | 3:05 | 24:40 |
| 14 | Conclusion and references | S27-S28 | 0:55 | 25:35 |
| 15 | Backup slides | S11a, S15, S16 | not narrated | |

Narration outside the demo and S26a is 3,033 words. Total: 25:35. The total includes 3:20 for the demo, 0:20
for S26a and 0:10 for Don's own lines on S26. If the take runs long, the first cuts are S5b
(0:20) and the ablation half of S20 (0:25).

## Slide list

### Section 1: Title and the two-minute pitch (template slides 1 and 2)

**S1. Title** (0:10)
- Graph Neural Network Evaluator for Narrative Flow
- Team 10: Donald Stolz, Storm Stokes
- AI 570 Deep Learning, Fall 2026, Penn State
- Instructor: Prof. Wenlei Bai
- Figure: none (template title layout)

**S2. Two minutes: why this project** (1:05)
- Context: NextWork, hands-on technical projects, written by company writers and by community authors using an LLM project generator
- Problem: too many projects to review by hand, and a correct project can still be hard to follow (narrative flow)
- The idea: sections become nodes of a graph, and a graph neural network grades the project A to D
- The question: does the graph help, or does a simpler model do as well?
- Figure: three panels, "a project page" → "its section graph" (`c11_1.png`) → "A / B / C / D".

### Section 2: Context, problem and challenges (template slides 3 and 4)

**S3. Context and introduction** (0:25)
- Narrative flow asks one question: does the main path build the one thing the project promises?
- Each step should make or use that thing
- The promise should be delivered by the last step
- A project can be technically correct and still fail this
- Figure: the section list of one project (intro, step titles, conclusion), as built in the deck.

**S4. Problem and challenges** (1:00)
- Problem statement: input a project's content JSON, output a narrative-flow grade, A to D (graph classification, four ordered classes)
- Proposal targets: 85% exact accuracy, 90% within one tier
- Challenge 1, business: more projects than people can review
- Challenge 2, data: no ready-made grades. The proposal planned about 400 hand labels
- Challenge 3, modelling: a small dataset, and C and D matter most, so a pass (A/B) vs flag (C/D) task is reported too
- Figure: none.

### Section 3: Related work and state of the art (template slide 5)

**S5. Related work and state of the art** (0:55)
- Nadeem et al. (2019): discourse-aware neural essay scoring; simpler models can win when labeled data is small
- Farag et al. (2018): coherence model on neighbouring sentences, tested on text made incoherent on purpose
- Liu et al. (2023): a GCN over document graphs for coherence assessment and essay scoring
- What is different here: hands-on technical projects, not essays; sections as nodes
- The dataset was collected for this project and is not used in any other published work
- Figure: three-row table (paper, idea, what this project takes from it). The full list of seven references is on S28.

### Section 4: Overview of solution, contributions, importance (template slide 6)

**S5a. Overview of solution and contributions** (0:40)
- The solution in one line: content JSON → section graph → GNN → A / B / C / D
- Contribution 1: a pipeline that turns a project's JSON into a graph
- Contribution 2: graph convolution and graph attention layers written in Keras from the papers
- Contribution 3: three baselines that see the same content with less structure
- Contribution 4: one evaluation protocol with grouped splits, and a saved model that grades a new project
- Figure: the one-line diagram.

**S5b. Importance and impacts** (0:20)
- For NextWork: a grade per project points editors at the weak projects first
- For learners: fewer published projects that are hard to follow
- For the research: an idea from essay grading, tested on step-by-step technical instructions with little labeled data
- Figure: none.

### Section 5: Data collecting (template slide 7)

**S6. Dataset: source and collection** (0:25)
- Source: NextWork (https://nextwork.ai/). I am a project writer there; use in this course was cleared; collected read-only
- 450 projects: 249 written by the NextWork team, 201 by community authors
- 188 are labeled, 262 are not
- Figure: one bar split 249 / 201, with the labeled share (161 and 27) marked.

**S7. One project as data** (0:40)
- One JSON record per project: id, title, url, author type, content, label
- Content: intro, steps (a list), secretMission, missionAccomplished, sometimes beforeYouGo
- Each section is a list of typed blocks: paragraph, heading, list, code, image, callout, validation, quiz
- Figure: annotated tree of one project JSON, collapsed to two levels.

**S8. Where the A to D grades come from** (1:15)
- `don-review`, 51: Don's own grade against the rubric (A: promise kept, every main step builds toward it. D: promise not kept, or fewer than half the steps build toward it)
- `human-blind-grade`, 11: an existing blind human score, 0 to 100. A ≥ 85, B 78-84, C 70-77, D < 70
- `eval-full-nf-uncapped`, 26: share of narrative-flow rules passed in NextWork's automated evaluation, recent projects only. A ≥ 78%, B 72-77.9%, C 66-71.9%, D < 66%. Weaker than a human grade
- `v1-nextwork-rule`, 100: every project the NextWork team wrote for version 1 of the platform is A (hand-written, reviewed before release)
- Not used: grades from large language models (agreement with human grades under 45% in every one of ten rounds, 61% required)
- Figure: four-row table (source, how the grade was made, count).

**S9. The dataset as used** (0:45)
- 188 labeled projects: A 119, B 30, C 13, D 26
- 100 of the 188 labels are the version 1 rule, all A
- Labeled NextWork projects: 161 (A 118, B 24, C 11, D 8). Labeled community projects: 27 (A 1, B 6, C 2, D 18)
- Sections per project: min 7, median 10, max 17. Words per project: median 8,800
- Figure: stacked bar or table of grade by label source (don-review A 12, B 17, C 3, D 19; eval A 4, B 8, C 8, D 6; human-blind A 3, B 5, C 2, D 1; v1 rule A 100), plus the left panel of `c11_0.png` (sections per project).

### Section 6: Data preprocessing (template slide 8)

**S10. Data preprocessing: from JSON to graph nodes** (1:00)
- One node per section: intro, each step, secret mission, mission accomplished, before you go
- Section text → frozen sentence encoder all-MiniLM-L6-v2 → 384-d vector
- The encoder reads at most 256 word pieces, so sections are split into chunks of at most 250, embedded, averaged
- 398 features per node: 384 embedding + 1 position + 5 section type + 1 log word count + 7 block-type counts
- Figure: pipeline diagram, "section text → chunks → encoder → mean → 384-d" joined with the 14 structural features.

**S11. Data preprocessing: edges** (0:50)
- Sequence edges between consecutive sections
- Intro ↔ mission accomplished
- Similarity edges between non-adjacent sections with cosine similarity at or above a threshold (0.6, 0.7 or 0.8, chosen by cross-validation)
- Non-adjacent pairs (15,400): median cosine 0.56, 90th percentile 0.75. At or above 0.6 / 0.7 / 0.8: 40.5% / 17.9% / 3.7%
- Edges per project: 9.6 with sequence edges only; 23.4 / 15.6 / 10.6 with similarity at 0.6 / 0.7 / 0.8
- Figure: `c11_1.png` (one project's graph: sequence edges solid grey, other edges dashed orange) and the right panel of `c11_0.png` (cosine histogram with the three thresholds).

### Section 7: Methodology, model selection and parameters (template slides 9 and 10)

**S12. Methodology: five models, each seeing more structure** (1:10)
- TF-IDF + logistic regression: vocabulary only, no structure
- Mean-pooled MLP: the same node features, no order, no edges (51,588 parameters)
- Bidirectional GRU: section order, no graph (178,692)
- GCN: the graph (59,844)
- GAT: the graph, with learned attention per edge (68,260)
- Two more rows in the results tables: GCN with sequence edges only (ablation), and "Author type only" (a reference, not a model)
- Figure: ladder table, model × "sees words / sees section features / sees order / sees graph" × parameters.

**S13. Model selection and parameters** (0:45)
- GCN layer: H' = σ(D^-1/2 Â D^-1/2 H W), a degree-normalised average over neighbours (Kipf & Welling, 2017)
- GAT layer: each node learns a weight per neighbour, softmax over neighbours, four heads (Veličković et al., 2018)
- Two graph layers → masked mean-and-max readout → softmax over A, B, C, D
- Own implementations of the paper equations; the attention layer is checked against a loop-based NumPy version
- Chosen by cross-validation: GCN 128-64 units, similarity ≥ 0.7. GAT 32 units × 4 heads, similarity ≥ 0.6
- GCN uses ReLU, GAT uses ELU. Dropout and L2 weight decay on both
- Figure: architecture block diagram with the GCN equation.

### Section 8: Network training, validation and testing (template slide 11)

**S14. Network training, validation and testing** (1:05)
- Test set held out once: 150 train / 38 test (A 95 / 24, B 24 / 6, C 10 / 3, D 21 / 5), stratified by grade and grouped
- Groups: 370 before duplicate control, 356 after (14 merged at cosine ≥ 0.95). All projects by one community author share a group
- 5-fold stratified group cross-validation on the 150 (120 train / 30 validation per fold) selects by macro-F1
- Adam, sparse categorical cross-entropy, balanced class weights, batch size 32, seed 42, early stopping (patience 15)
- Final refit: 128 fit, 22 early-stopping, 38 test
- Metrics: exact and within-one-tier accuracy (the targets), macro-F1 (selection), quadratic weighted kappa, C/D recall (detail on backup slide S16)
- Figure: split diagram (188 → 150 / 38, then 5 folds, then 128 / 22).

### Section 9: Evaluations and performance, comparing baseline models (template slide 12)

**S17. Cross-validation: model selection** (0:50)
- Table, six rows, from RESULTS.md "Model selection": best config, CV macro-F1, accuracy, QWK, C/D recall, each as mean ± SD
- CV macro-F1: TF-IDF + LR 0.47 ± 0.09; MLP 0.48 ± 0.06; BiGRU 0.44 ± 0.08; GCN 0.46 ± 0.11; GAT 0.47 ± 0.06; GCN (seq. edges) 0.44 ± 0.11
- Means span 0.44 to 0.48, fold SDs 0.06 to 0.11: the differences are inside the spread
- Chosen GNN: GAT (0.47 vs GCN 0.46). Best baseline: MLP (0.48)
- Figure: the table. No CV bar chart is in `figures/`.

**S18. Test set: all models** (1:15)
- Table, seven rows, from RESULTS.md "Test set": accuracy, within one, macro-F1, QWK, C/D recall. Last row: "Author type only (reference, not a model)": 0.711, 0.842, 0.374, 0.524, 0.375
- GAT (saved model): 73.7% exact (target 85%, not met), 89.5% within one tier (target 90%, not met by one project in 38)
- All six models: 71.1% to 76.3%, a spread of two projects. Highest: TF-IDF + LR, 76.3%
- Author type only: predicts A for every NextWork project and D for every community project. 71.1% accuracy. QWK 0.52 vs 0.71 to 0.77 for the models
- Recall per grade, GAT: A 0.958, B 0.333, C 0.000, D 0.600. C recall is 0.000 for every row
- Figure: `c24_0.png` (test bars) with the 85% and 90% targets marked, beside the table.

**S19. Where the models go wrong** (0:55)
- GAT: A 23 of 24 right. B: 2 right, 2 graded C, 2 graded D. C: all 3 graded B. D: 3 right, 2 graded B
- Four misses are two tiers off
- No C or D project was graded A by either model
- GAT and MLP matrices differ by one B project
- Figure: `c26_0.png` (GAT) and `c26_1.png` (MLP) side by side.

**S20. Similarity edges and the pass / flag task** (1:00)
- Ablation, GCN 128-64: CV macro-F1 0.440 (SD 0.108) with sequence edges only, 0.451 (SD 0.107) with similarity edges. Test accuracy 0.737 for both
- No measurable gain from similarity edges
- Pass vs flag: every model flags 3 of the 8 C/D test projects (recall 0.375). ROC AUC 0.85 to 0.89 for the models
- Author type only (reference): flag precision 0.750, flag recall 0.375, ROC AUC 0.671
- All 3 flagged projects are community D projects. NextWork authors: 5 C/D test projects, none flagged by any model
- Figure: ablation table on the left, `c28_0.png` (ROC curves) on the right.

### Section 10: Outcomes and findings (template slide 13)

**S21. Outcomes and findings: graph structure did not measurably help** (1:15)
- CV gaps between models are inside the fold spread. On test, a baseline matches the graph networks, and the author-type reference matches them on accuracy
- Targets not met: 73.7% exact against 85%, 89.5% within one tier against 90%
- 23 of the 38 test projects are rule-A version 1 projects. Every model gets all 23 right
- On the other 15 test projects, the GAT gets 5 right (33%)
- Only 9 of the 38 test projects carry a human grade (don-review 6, human-blind-grade 3). On those 9 the GAT gets 5 right; TF-IDF + LR 6, GCN 5, MLP 4, BiGRU 4, GCN (seq. edges) 5, author type only 4
- All 6 test projects labeled by the automated evaluation are graded wrong by every model
- Figure: by-label-source table from RESULTS.md (rows: v1-nextwork-rule n 23, don-review n 6, human-blind-grade n 3, eval-full-nf-uncapped n 6; columns: the six models and "Author type only").

### Section 11: What the code does

**S22. What the code does** (0:30)
- One notebook in the course template's order, run top to bottom (12 min 16 s)
- Parses projects, embeds sections, builds graphs, runs cross-validation, evaluates five models and the ablation, saves the chosen GNN
- Saved model: `narrative_flow_gnn.keras`, GAT, 68,260 parameters, 0.87 MB, plus `narrative_flow_gnn_config.json`. The reloaded model reproduces the test predictions
- Dataset zip: `data/projects.jsonl`, `data/embeddings.npz`, `data/LABELS.md`
- Figure: deliverables map.

### Section 12: Demo (template slide 16, kept here; see "Section order")

**S23. Demonstration** (3:20)
- Open the notebook and the saved model (GAT)
- One test-set project: *AI Finance Agent with Amazon Bedrock*, true label A
- Predicted A: P(A) 0.932, P(B) 0.050, P(C) 0.003, P(D) 0.015
- Attention: highest on the intro, then steps 2 to 4 and mission accomplished; lowest on step 1. An indication, not an exact attribution
- Figure: holding slide with `c34_0.png`. The demonstration is live in the notebook; see DEMO.md.

### Section 13: Lessons learned and perspectives (template slide 14)

**S24. Limitations** (1:20)
- The test set is not pure human ground truth: 23 of 38 test labels are the v1 rule, 6 are the automated evaluation, 9 are human grades
- Grade and author type are confounded: the reference row matches every model on accuracy
- 100 of 188 labels (53%) are one rule, all A
- C is not learned: 13 C projects in total, 0 of 3 recalled on test
- Overfitting: GAT training accuracy about 93%, stopping-set accuracy near 64%, stopping-set loss lowest near epoch 16 (128 training graphs)
- Test set of 38: one project is 2.6 points of accuracy
- Large language models could not label the 262 unlabeled projects to the required agreement
- Figure: `c22_1.png` (GAT training history).

**S25. Perspectives: what I would do next** (0:35)
- More human grades, chosen to break the grade and author tie: NextWork projects that are C or D, community projects that are A or B
- Evaluate inside each author type
- Fine-tune the encoder, or block-level graphs (one node per paragraph or code block)
- Figure: none.

**S26. Lessons learned** (0:50)
- The labels were harder than the model
- Check the measurement before trusting it (language-model graders: under 45% agreement, 61% required)
- Add a reference that needs no learning (the author-type row)
- Leakage hides in the data: 14 near-duplicate groups merged; splits are grouped
- `TODO-Don: your own words on difficulties and collaboration. A suggested draft is in SCRIPT.md, marked as a suggestion.`
- Figure: none.

**S26a. My feedback on the project** (0:20)
- `TODO-Don: your feedback on the final project. A suggested draft is in SCRIPT.md, marked as a suggestion.`
- Figure: none.

### Section 14: Conclusion and references (template slide 15)

**S27. Conclusion** (0:40)
- Built: a project-to-graph pipeline, two graph layers in Keras, three baselines, one evaluation protocol
- GAT on 38 held-out projects: 73.7% exact, 89.5% within one tier. Short of the 85% / 90% targets
- No better than the simpler models. Graph structure did not measurably help on this dataset
- 3 of 8 C/D test projects caught, none of the 3 C projects
- A grader is only as good as its grades, and these were tied to who wrote the project
- Figure: none.

**S28. References and credits** (0:15)
- Farag et al. (2018); Kipf & Welling (2017); Liu et al. (2023); Nadeem et al. (2019); Reimers & Gurevych (2019); Veličković et al. (2018); Wang et al. (2020)
- NextWork projects, https://nextwork.ai/; all-MiniLM-L6-v2 model card (Apache 2.0)
- Graph layers are own implementations of the papers; no GNN library code copied
- Thank you; questions go in the discussion thread
- Figure: none.

### Section 15: Backup slides (template slide 17)

**S11a. Backup: data preprocessing, cleaning, scaling, imbalance** (not narrated)
- Missing data: a section with no text is dropped; a project must keep at least 3 sections
- Scaling: the 8 count features are log-transformed, then standardised with the mean and standard deviation of the fitting graphs only. Each section embedding is L2-normalised after its chunk vectors are averaged
- Duplicates: projects that share a URL, a normalised title, or a mean-embedding cosine of 0.95 or more are put in one group (14 groups merged)
- Imbalance: balanced class weights and stratified splits. No data augmentation
- Figure: four-row table.

**S15. Backup: can the models learn order at all?** (not narrated)
- Before the real labels: original projects vs copies with their steps shuffled
- Mean-pooled MLP: 0.50 on every seed, by construction
- GCN: 0.921 / 0.868 / 0.763 over three seeds. BiGRU: 0.974 / 0.921 / 0.842
- Limit: built from three projects. Shuffled copies were not used as C or D labels
- Figure: three-row table.

**S16. Backup: metrics** (not narrated)
- Exact accuracy and within-one-tier accuracy (the proposal targets)
- Macro-F1 (model selection) and quadratic weighted kappa
- Per-grade recall, with C/D recall called out
- Pass vs flag: precision, recall, ROC AUC
- Figure: none.
