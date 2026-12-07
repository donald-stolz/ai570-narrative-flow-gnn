# Results: AI 570 Final Project (Team 10)

Single source for every number the report, slides, Readme and video quote. Every value is from the
executed notebook `Donald Stolz-Storm Stokes-Code.ipynb`, run 2026-12-06 on the labeled data
(`jupyter nbconvert --execute`, exit 0, 12 min 16 s), with the cell it came from.

Status: **final run done.** Labels are human grades, one rule and NextWork's evaluation scores; no
model-written (auto) labels are used (see `data/LABELS.md`).

## Headline (R28)

On 38 held-out projects, the graph network chosen by cross-validation (GAT) graded 73.7% exactly
right and 89.5% within one tier. That is short of the 85% / 90% targets, and no better than the
simpler models: all six scored between 71.1% and 76.3%, and a reference that looks only at who wrote
the project (NextWork team or community) scored 71.1%. Graph structure did not measurably help on
this dataset. The models caught 3 of 8 C/D test projects and none of the 3 C projects.

## Data (cells "Data Preprocessing")

| Quantity | Value | Cell |
|---|---|---|
| Projects / labeled / unlabeled | 450 / 188 / 262 | load cell |
| Grade counts A / B / C / D | 119 / 30 / 13 / 26 | load cell |
| Label sources | v1-nextwork-rule 100 (all A); don-review 51 (A 12, B 17, C 3, D 19); eval-full-nf-uncapped 26 (A 4, B 8, C 8, D 6); human-blind-grade 11 (A 3, B 5, C 2, D 1) | explore cell (crosstab) |
| Author type, all 450 | NextWork 249, community 201 | explore cell (crosstab) |
| Author type, labeled | NextWork 161 (A 118, B 24, C 11, D 8); community 27 (A 1, B 6, C 2, D 18) | explore cell (crosstab) |
| Era | 100 legacy (v1) NextWork projects, all A by rule; 350 recent | LABELS.md, dataset |
| Sections (nodes) per project (min / median / max) | 7 / 10 / 17 | explore cell (describe) |
| Words per project (min / median / max) | 2,317 / 8,800 / 31,309 | explore cell (describe) |
| Non-adjacent section pairs: cosine median, 90th percentile | 0.56, 0.75 (15,400 pairs) | explore cell |
| Share of non-adjacent pairs at or above 0.6 / 0.7 / 0.8 | 40.5% / 17.9% / 3.7% | explore cell |
| Edges per project: sequence only; with similarity at 0.6 / 0.7 / 0.8 | 9.6; 23.4 / 15.6 / 10.6 | train-helpers cell |
| Split groups | 370 before duplicate control, 356 after (14 merged at cosine >= 0.95) | load cell |
| Train / test sizes | 150 / 38 (A 95 / 24, B 24 / 6, C 10 / 3, D 21 / 5) | split cell |
| CV folds | 5 folds of 120 train / 30 validation | split cell |
| Final refit | 128 fit, 22 early-stopping, 38 test | final-fit cell |

## Model selection (cell "5-fold CV", 70 fits in 7.5 min; mean ± SD over folds)

| Model | Best config | CV macro-F1 | CV accuracy | CV QWK | CV C/D recall |
|---|---|---|---|---|---|
| TF-IDF + LR | C=1.0 | 0.47 ± 0.09 | 0.71 ± 0.05 | 0.62 ± 0.15 | 0.62 ± 0.23 |
| MLP (mean-pool) | n/a | 0.48 ± 0.06 | 0.67 ± 0.05 | 0.66 ± 0.05 | 0.69 ± 0.27 |
| BiGRU (sequence) | n/a | 0.44 ± 0.08 | 0.66 ± 0.07 | 0.66 ± 0.07 | 0.73 ± 0.34 |
| GCN | 128-64 units, similarity >= 0.7 | 0.46 ± 0.11 | 0.67 ± 0.07 | 0.66 ± 0.10 | 0.63 ± 0.28 |
| GAT | 32 units x 4 heads, similarity >= 0.6 | 0.47 ± 0.06 | 0.66 ± 0.05 | 0.66 ± 0.04 | 0.72 ± 0.21 |
| GCN (seq. edges) | 128-64 units | 0.44 ± 0.11 | 0.65 ± 0.06 | 0.64 ± 0.08 | 0.66 ± 0.22 |

- R12: similarity threshold 0.7 for the GCN (128-64), 0.6 for the GAT (32 units, 4 heads).
- R13: GNN chosen on CV macro-F1: **GAT** (0.47 vs GCN 0.46). Best baseline on CV: **MLP (mean-pool)** (0.48).
- The six CV macro-F1 means span 0.44 to 0.48; the fold SDs are 0.06 to 0.11. The differences between models are inside the spread.

## Test set (cells "Model Evaluation"; 38 projects, one split)

| Model | Accuracy | Within one | Macro-F1 | QWK | C/D recall | Flag precision | Flag recall | ROC AUC |
|---|---|---|---|---|---|---|---|---|
| TF-IDF + LR | 0.763 | 0.868 | 0.463 | 0.732 | 0.375 | 0.500 | 0.375 | 0.888 |
| MLP (mean-pool) | 0.711 | 0.868 | 0.420 | 0.714 | 0.375 | 0.429 | 0.375 | 0.854 |
| BiGRU (sequence) | 0.711 | 0.895 | 0.427 | 0.720 | 0.375 | 0.500 | 0.375 | 0.875 |
| GCN | 0.737 | 0.868 | 0.452 | 0.720 | 0.375 | 0.500 | 0.375 | 0.875 |
| GAT (saved model) | 0.737 | 0.895 | 0.466 | 0.743 | 0.375 | 0.500 | 0.375 | 0.875 |
| GCN (seq. edges) | 0.737 | 0.921 | 0.478 | 0.765 | 0.375 | 0.500 | 0.375 | 0.888 |
| Author type only (reference, not a model) | 0.711 | 0.842 | 0.374 | 0.524 | 0.375 | 0.750 | 0.375 | 0.671 |

Proposal targets: 85% exact accuracy, 90% within one tier.

- R15: the GAT reaches 73.7% exact (target 85%, not met) and 89.5% within one tier (target 90%, not met by one project in 38). Only the sequence-edges GCN passes 90% within one tier (92.1%).
- One test project is 2.6 points of accuracy (1 / 38). The spread between the six models, 71.1% to 76.3%, is two projects.
- "Author type only" predicts A for every NextWork project and D for every community project (the most common training grade of each). It matches the models on accuracy and C/D recall, and is well below them on QWK (0.52 vs 0.71 to 0.77) and ROC AUC (0.67 vs 0.85 to 0.89).

### Recall per grade (R16; test has A 24, B 6, C 3, D 5)

| Model | A | B | C | D |
|---|---|---|---|---|
| TF-IDF + LR | 1.000 | 0.333 | 0.000 | 0.600 |
| MLP (mean-pool) | 0.958 | 0.167 | 0.000 | 0.600 |
| BiGRU (sequence) | 0.958 | 0.333 | 0.000 | 0.400 |
| GCN | 0.958 | 0.333 | 0.000 | 0.600 |
| GAT | 0.958 | 0.333 | 0.000 | 0.600 |
| GCN (seq. edges) | 0.958 | 0.333 | 0.000 | 0.600 |
| Author type only | 1.000 | 0.000 | 0.000 | 0.600 |

### Confusion matrices (R17; confusion cell; rows true, columns predicted A B C D)

| True | GAT | MLP (best baseline on CV) |
|---|---|---|
| A (24) | 23, 1, 0, 0 | 23, 1, 0, 0 |
| B (6) | 0, 2, 2, 2 | 0, 1, 2, 3 |
| C (3) | 0, 3, 0, 0 | 0, 3, 0, 0 |
| D (5) | 0, 2, 0, 3 | 0, 2, 0, 3 |

No C or D project was graded A by either model. All 3 C projects were graded B. The two matrices differ by one B project.

### Ablation: similarity edges (R18; ablation cell; GCN 128-64)

| | Sequence edges only | With similarity edges |
|---|---|---|
| CV macro-F1 (similarity arm = mean of 3 thresholds) | 0.440 (SD 0.108) | 0.451 (SD 0.107) |
| Test accuracy | 0.737 | 0.737 |
| Test macro-F1 | 0.478 | 0.452 |
| Test C/D recall | 0.375 | 0.375 |

The similarity edges change CV macro-F1 by 0.011, a tenth of the fold SD. No measurable gain.

### By label source and author type (R20; by-source cell; accuracy on the test set)

| Group | n | TF-IDF + LR | MLP | BiGRU | GCN | GAT | GCN (seq.) | Author type only |
|---|---|---|---|---|---|---|---|---|
| v1-nextwork-rule (all A) | 23 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| don-review | 6 | 0.833 | 0.667 | 0.500 | 0.833 | 0.667 | 0.667 | 0.500 |
| human-blind-grade | 3 | 0.333 | 0.000 | 0.333 | 0.000 | 0.333 | 0.333 | 0.333 |
| eval-full-nf-uncapped | 6 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| NextWork authors | 34 | 0.735 | 0.706 | 0.735 | 0.706 | 0.735 | 0.735 | 0.706 |
| Community authors | 4 | 1.000 | 0.750 | 0.500 | 1.000 | 0.750 | 0.750 | 0.750 |

- 23 of the 38 test projects are rule-A legacy projects, and every model gets all 23 right. On the other 15 test projects the GAT gets 5 right (33%).
- Only 9 of the 38 test projects carry a human grade (don-review 6, human-blind-grade 3). On those 9 the GAT gets 5 right (4 of 6 and 1 of 3); TF-IDF + LR gets 6, the GCN 5, the MLP 4, the BiGRU 4, the sequence-edges GCN 5, the author-type reference 4.
- Every model gets all 6 test projects labeled by NextWork's automated evaluation wrong.
- C/D recall among NextWork authors is 0 for every model (5 C/D projects, none flagged). All 3 flagged C/D projects are community D projects, which the author-type reference also flags.

## Saved model (R22)

| Item | Value | Cell |
|---|---|---|
| Model saved as `narrative_flow_gnn.keras` | GAT, 32 units x 4 heads, all edges, similarity threshold 0.6; 0.87 MB; `narrative_flow_gnn_config.json` holds the config and count scaling | save/reload cell |
| Parameters | 68,260 | final-fit cell |
| Reload reproduces test predictions | yes | save/reload cell |
| Final-fit epochs (early stopping) | MLP 49, BiGRU 28, GCN 30, GAT 32, GCN (seq.) 36 | final-fit cell |
| Overfitting (GAT training history figure) | training accuracy rises to about 93%; stopping-set accuracy stays near 64%; stopping-set loss is lowest near epoch 16 and rises after | final-fit cell |

## Demo (R23, R24; demo cell, DEMO_INDEX default)

- Project: *AI Finance Agent with Amazon Bedrock*. True label A, predicted A. P(A) = 0.932, P(B) = 0.050, P(C) = 0.003, P(D) = 0.015.
- Attention received (GAT): highest on the intro, then steps 2 to 4 and mission accomplished; lowest on step 1 ("Before We Start"). An indication, not an exact attribution.

## Issues seen in the results (R26)

0. The test set is not pure human ground truth: 23 of 38 test labels come from the v1 rule and 6 from NextWork's automated evaluation; 9 are human grades. The headline accuracy is mostly the rule.
1. Grade and author type are confounded: the reference row matches every model on accuracy.
2. 53% of labels (100 of 188) are one rule (v1 NextWork = A); they make up 23 of 38 test projects and inflate accuracy.
3. C is not learned: 13 C projects in total, 0 of 3 recalled on test.
4. Models overfit within about 16 epochs on 128 training graphs.
5. Test set of 38: one project moves accuracy by 2.6 points; the model ranking on test is not reliable.
6. Large language models could not label the 262 unlabeled projects to the required agreement (under 45% exact in every round, 61% required), so they were left unused.

## Fixed facts (measured in this run, not results)

- Node features: 398 per node (384 embedding + 1 position + 5 section type + 1 log words + 7 block counts); `parts/data/graphs.py`.
- Encoder input limit: 256 word pieces (model card, line 115); sections chunked at ≤ 250 word pieces, 0% truncated on the fixtures (`parts/data/NOTES.md`).
- Parameter counts at default sizes (398 features, 4 classes): MLP 51,588; BiGRU 178,692; GCN (128-64) 59,844; GCN (64-32) 27,876; GAT 68,260 (`parts/*/test_*.py`, smoke run final-fit cell).
