# eval piece: choices INTERFACE.md does not settle

- **macro_f1** averages F1 over the classes present in `y_true` or in the predictions (sklearn
  `labels=` that set, `zero_division=0`). A grade absent from both is left out, so a perfect model
  scores 1.0 on a test set without D projects. A grade that is predicted but never true counts
  with F1 = 0.
- **qwk** passes `labels=range(n_classes)` to `cohen_kappa_score`, so the A-to-C distance stays 2
  when B is missing. It is `None` when undefined (one class on both sides).
- **None, not NaN**, marks undefined values: `recall_per_class[g]` with no support, `cd_recall`
  with no true C/D, `qwk` as above, and `roc_auc`/`fpr`/`tpr`/`thresholds` when one binary class is
  missing. Format with care (e.g. `f"{v:.2f}" if v is not None else "n/a"`).
- **evaluate_binary** adds two keys beyond the interface: `threshold` (0.5) and
  `support = {"pass": n, "flag": n}`. ROC arrays are plain lists (JSON-safe; the first threshold
  is `inf`, as sklearn returns it).
- **Splits** return sorted index arrays. `cv_folds` indexes whatever `y` it is given: for CV
  inside the training set, call `cv_folds(y[tr], groups[tr])` and map back with `tr[idx]`. Both
  assert `y >= 0` and that no group crosses the split. sklearn warns if a grade has fewer groups
  than `n_splits`; that warning is left visible.
- **Colours follow position**: the n-th model in `plot_model_comparison` (row order) and in
  `plot_roc` (dict order) gets the n-th colour of the validated palette (blue, orange, aqua,
  yellow, magenta, green, violet, red). Pass the models in the same order to both, and a model
  keeps its colour across figures.
- **plot_confusion** shades by row share (per-grade recall) and prints count plus row %, so a rare
  grade's row is as readable as a common one. Optional `class_names=` argument.
- **plot_model_comparison** takes model names from a `model` column, else the index; draws
  `<metric>_std` columns as +/- 1 SD error bars; optional `ylabel=` (default "Score"; say "Test
  score" or "CV mean" in the title or label).
- **plot_history** accepts a keras `History` or its `.history` dict; accuracy is the first key
  containing "acc"; validation curves are skipped when absent.
- **draw_project_graph** is an arc diagram: nodes left to right, sequence edges solid grey,
  every other edge a dashed orange arc above the line (height grows with the span), self-loops
  ignored. Real nodes must come first (padding last), as the data piece produces. Labels turn
  "Step 3: Title" into "3. Title" and cut at 22 characters (`max_label=`). With `node_weights`,
  node colour and size both follow the weight, with a colour bar labelled "Node weight".
- **Figures are returned, not closed.** In a notebook the inline backend shows every open figure
  at the end of the cell, so end the cell with `plt.show()` or assign the figure
  (`fig = plot_roc(...)`) rather than leaving a bare call as the last line, or it shows twice.
  Styling uses `plt.rc_context`, so the notebook's global rcParams are untouched.
- Imports: numpy, pandas, scikit-learn, matplotlib, networkx, plus the standard-library `re`.
