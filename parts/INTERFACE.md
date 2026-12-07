# Joins between the build pieces (fixed before wave 1, 2026-12-04)

Every piece is a single self-contained Python module (no imports between `parts/` modules), because
the notebook build pastes each module into a notebook cell, in this order: data, eval, baselines, gnn.
Keras 3 on the TensorFlow backend (`import keras`, `from keras import layers, ops`), scikit-learn,
numpy, pandas, matplotlib, networkx. No other dependencies. Course venv:
`source "/home/don/PSU/AI-570/Assignment 1- Questions and Dataset/jupyter_env/bin/activate"`.

## Labels

Grades are `A`, `B`, `C`, `D`, encoded `GRADES = ["A", "B", "C", "D"]`, `y = GRADES.index(grade)`
(0 = A ... 3 = D). Unlabeled projects get `y = -1`. Binary task: `flag = (y >= 2)` (C or D).

## Data record (`projects.jsonl`, one JSON object per line)

```
{"id": str, "title": str, "url": str, "version": str,
 "author_type": "nextwork" | "community",
 "group": str (optional; defaults to id; records sharing a group stay in one fold),
 "project": {"intro": {"blocks": [...]}, "steps": [{"title": str, "blocks": [...]}, ...],
             "secretMission": {...}, "missionAccomplished": {...}, "beforeYouGo": {...} (optional)},
 "label": {"grade": "A".."D", "source": str, "evidence": str} | null}
```

Real examples of `project`: `parts/fixtures/*/project.json` (three published NextWork projects).
Blocks nest: `step` and `callout`, `validationBox`, `secretMission` blocks have child `blocks`;
`tabGroup` has `tabs`; `paragraph`/`heading` have `content` (list of inline nodes with `text`);
`list` has `items`; `code` has `code`; `image` has `alt`; `validation` and `callout` have `title`.

## Graph and features (data piece)

Nodes, in order: intro, each step, secretMission, missionAccomplished, beforeYouGo (when present
and non-empty). Node feature vector, length `N_FEATURES = 384 + 1 + 5 + 1 + 7 = 398`:
`[sentence embedding (384, all-MiniLM-L6-v2, L2-normalised), relative position i/(n-1),
section-type one-hot (intro, step, secretMission, missionAccomplished, beforeYouGo),
log1p(word count), log1p counts of block types (paragraph, heading, code, image, validation, quiz, callout)]`.

Adjacency `A[i, j]` is 0/1, symmetric, with self-loops (`A[i, i] = 1` for real nodes), not normalised
(the GNN layers normalise). Edges: consecutive nodes; intro <-> missionAccomplished; and, when
`edges="all"`, pairs of non-adjacent nodes with cosine similarity >= `sim_threshold`. Padding rows
and columns are all zero; `mask[i] = 1.0` for real nodes, `0.0` for padding.

```
load_dataset(path, embeddings_path="embeddings.npz", edges="all", sim_threshold=0.5, max_nodes=None)
  -> X (n, max_nodes, 398) float32, A (n, max_nodes, max_nodes) float32, mask (n, max_nodes) float32,
     y (n,) int64, groups (n,) str ndarray, meta pandas.DataFrame
```
`meta` columns: `id, title, group, author_type, label_source, grade, n_nodes, n_words, text`
(`text` = all section texts joined by newlines, for TF-IDF), `section_names` (list of node labels,
e.g. `["Intro", "Step 1: Set up", ..., "Mission accomplished"]`).

## Model builders (baselines and gnn pieces)

Every Keras builder: `build_<name>(n_features, n_classes, **hyperparams) -> keras.Model` with three
inputs in this order, named `X` (None, None, n_features), `A` (None, None, None), `mask` (None, None),
output softmax over `n_classes`. Variable `max_nodes` (None) so one model takes any padding.
Baselines ignore inputs they do not use (they still declare them). Compiled is not required: the
notebook compiles. Custom layers are `@keras.saving.register_keras_serializable(package="nfgnn")` and
implement `get_config`, so `model.save("x.keras")` then `keras.models.load_model("x.keras")`
round-trips with identical predictions.

Non-Keras baseline: `fit_tfidf_lr(texts, y, class_weight="balanced", C=1.0) -> sklearn Pipeline`
with `predict_proba`.

## Evaluation (eval piece)

```
evaluate(y_true, y_prob, n_classes=4) -> dict
  accuracy, within_one, macro_f1, qwk, recall_per_class (dict A..D), cd_recall,
  confusion (n_classes x n_classes list), support (dict A..D)
evaluate_binary(y_true, y_prob) -> dict   # y_prob is the 4-class prob; flag prob = P(C)+P(D)
  precision, recall, f1, roc_auc, fpr, tpr, thresholds
holdout_split(y, groups, test_size=0.2, seed=42) -> (train_idx, test_idx)
cv_folds(y, groups, n_splits=5, seed=42) -> list of (train_idx, val_idx)
```
Splits are stratified by `y` and grouped by `groups` (`StratifiedGroupKFold`); a group never spans
both sides. Plots return a matplotlib Figure: `plot_confusion(cm, title)`, `plot_roc(results: dict
name -> evaluate_binary dict)`, `plot_history(history_dict, title)`, `plot_model_comparison(df)`,
`draw_project_graph(section_names, A, mask=None, node_weights=None, title=None)` (networkx; sequence
edges solid, other edges dashed).

## Additions for the 2026-12-05 code review fixes

Owners: data piece = `parts/data/`; tests piece = `parts/gnn/`, `parts/baselines/`, `parts/eval/`;
notebook piece = `parts/notebook/md/`, `parts/notebook/build_notebook.py`; packaging piece =
`parts/package/`, `parts/notebook/Readme.txt`, `parts/notebook/requirements.txt`.

**Count-feature scaling (data piece provides, notebook piece calls).** Only the 8 log1p count
columns are scaled (`COUNT_COLS = slice(390, 398)`: word count and the 7 block counts). Statistics
come from real nodes (`mask == 1`) of the fitting graphs only; padding rows stay all zero.
```
fit_count_scaler(X, mask, idx) -> {"mean": (8,) float32, "std": (8,) float32}   # std 0 -> 1
scale_counts(X, mask, scaler) -> X_scaled   # new array, same shape; input not modified
```
`load_dataset` keeps returning unscaled `X`. The notebook fits the scaler on the fitting graphs of
each fold (and of the final fit), and stores the final scaler as lists under `"count_scaler"` in
`narrative_flow_gnn_config.json` so the demo applies the same one.

**Duplicate control (data piece).** `load_dataset` raises `ValueError` on a repeated `id`. It gains
`dup_threshold=0.95` (None turns it off): records are put in one group when they share an explicit
`group`, share a non-empty `url`, have the same normalised title, or have mean-pooled section
embeddings with cosine >= `dup_threshold`. Merging is transitive; the merged name is the
alphabetically first group name in the set. `groups` and `meta["group"]` carry the merged groups.
```
near_duplicate_pairs(meta, X, mask, threshold=0.95) -> DataFrame[id_a, id_b, cosine, same_title, same_url]
```
is what the notebook displays once after loading.

**Embedding cache (data piece).** A cache entry is used only when a stored hash of that record's
section texts matches, so edited text or a reused id is re-encoded, never served stale. The `.npz`
keeps one `(n_nodes, 384)` array under each record id; hashes sit under separate keys that
`embed_sections` strips from its return value. Old caches without hashes are re-encoded once.

**Smoke mode (notebook piece).** The notebook raises `FileNotFoundError` naming the expected path
when `data/projects.jsonl` is missing. The smoke fixture is used only when the environment variable
`NARRATIVE_FLOW_SMOKE=1` is set.

**Layout (packaging piece).** The dataset zip holds a top-level `data/` folder (`data/projects.jsonl`,
`data/embeddings.npz`, `data/LABELS.md`), so unzipping both zips into one folder puts
`data/projects.jsonl` next to the notebook. Readme.txt and PLAN.md say exactly this.
