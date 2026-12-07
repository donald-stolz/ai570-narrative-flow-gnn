def cfg_label(hp, edges):
    """Short label: layer sizes (and heads), then the edge setting, e.g. '64-32, sim>=0.7' or '32x4h, seq'."""
    parts = []
    if "units" in hp:
        u = hp["units"]
        parts.append("-".join(map(str, u)) if isinstance(u, (tuple, list)) else str(u))
        if "heads" in hp:
            parts[-1] += f"x{hp['heads']}h"
    parts.append(f"sim>={edges[1]}" if edges[0] == "all" else "seq")
    return ", ".join(parts)


# 5-fold stratified group CV on the training split: picks each model's hyperparameters and edge threshold.
# Keras models early-stop on a grouped 15% carved from the fold's training part, so the validation fold
# they are scored on never steers training. Count features are scaled on the fold's fitting graphs only.
cv_rows = []
t0 = time.time()
for f, (a, b) in enumerate(folds):
    tr_all, va = train_idx[a], train_idx[b]
    fit_rel, stop_rel = holdout_split(y[tr_all], groups[tr_all], test_size=0.15, seed=SEED)
    tr, stop = tr_all[fit_rel], tr_all[stop_rel]
    X_fold, _ = scaled_X(tr)
    keras.utils.set_random_seed(SEED)
    pipe = fit_tfidf_lr(meta["text"].iloc[tr_all].tolist(), y[tr_all])   # no early stopping: all of it
    cv_rows.append({"model": "TF-IDF + LR", "config": "C=1.0", "fold": f, **evaluate(y[va], tfidf_proba(pipe, va))})
    for name, (builder, grid, edge_opts) in MODEL_SPECS.items():
        for hp in grid:
            for edges in edge_opts:
                model, _ = fit_keras(builder, hp, tr, stop, A_BY_EDGES[edges], X_fold)
                prob = model.predict(graph_inputs(va, A_BY_EDGES[edges], X_fold), verbose=0)
                cfg = cfg_label(hp, edges)
                cv_rows.append({"model": name, "config": cfg, "hp": hp, "edges": edges, "fold": f,
                                **evaluate(y[va], prob)})
                keras.backend.clear_session()
print(f"CV done: {len(cv_rows)} fits in {(time.time() - t0) / 60:.1f} min")

METRICS = ["accuracy", "within_one", "macro_f1", "qwk", "cd_recall"]
cv_df = pd.DataFrame(cv_rows)
cv_df[METRICS] = cv_df[METRICS].astype(float)   # undefined metrics come back as None -> NaN
SHOW = ["accuracy", "macro_f1", "qwk", "cd_recall"]
SHORT = {"accuracy": "acc", "macro_f1": "macro-F1", "qwk": "QWK", "cd_recall": "C/D rec", "within_one": "within-1"}
N_FOLDS = len(folds)


def mean_sd(vals):
    """'mean±SD' over the folds where the metric is defined; '(k/5)' marks a mean over fewer folds."""
    v = vals.dropna()
    if v.empty:
        return "undefined"
    return f"{v.mean():.2f}±{v.std():.2f}" + (f" ({len(v)}/{N_FOLDS})" if len(v) < N_FOLDS else "")


cv_summary = cv_df.groupby(["model", "config"]).apply(
    lambda g: pd.Series({m: mean_sd(g[m]) for m in SHOW}), include_groups=False)
print(f"{N_FOLDS}-fold CV on the training split, mean±SD over folds; (k/{N_FOLDS}) = metric undefined "
      "(a grade missing from the fold) in the other folds:")
display(cv_summary.rename(columns=SHORT))

# Best configuration per model by mean macro-F1.
best_cfg = {}
for name, grp in cv_df.groupby("model"):
    means = grp.groupby("config")["macro_f1"].mean()
    cfg = means.idxmax()
    row = grp[grp["config"] == cfg].iloc[0]
    sel = grp[grp["config"] == cfg]
    best_cfg[name] = {"config": cfg, "hp": row.get("hp"), "edges": row.get("edges"),
                      **{m: sel[m].mean() for m in METRICS}, **{m + "_std": sel[m].std() for m in METRICS},
                      **{m + "_str": mean_sd(sel[m]) for m in SHOW}}
best_df = pd.DataFrame({n: {"config": b["config"], **{m: b[m + "_str"] for m in SHOW}}
                        for n, b in best_cfg.items()}).T
print("Best configuration per model (by mean macro-F1):")
display(best_df.rename(columns=SHORT))
