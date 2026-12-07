# Refit every model with its best CV configuration, then predict the test set once. The Keras models train on
# 85% of the training split and early-stop on the other 15% (grouped); TF-IDF + LR has no early stopping and
# refits on 100% of it. Count features are scaled with statistics from the 85% fitting graphs.
fit_rel, stop_rel = holdout_split(y[train_idx], groups[train_idx], test_size=0.15, seed=SEED)
fit_idx, stop_idx = train_idx[fit_rel], train_idx[stop_rel]
X_final, COUNT_SCALER = scaled_X(fit_idx)
print(f"refit on {len(fit_idx)}, early-stopping set {len(stop_idx)}, test {len(test_idx)}")

test_probs, histories, final_models = {}, {}, {}
keras.utils.set_random_seed(SEED)
tfidf_pipe = fit_tfidf_lr(meta["text"].iloc[train_idx].tolist(), y[train_idx])
test_probs["TF-IDF + LR"] = tfidf_proba(tfidf_pipe, test_idx)
for name, (builder, _, _) in MODEL_SPECS.items():
    b = best_cfg[name]
    t0 = time.time()
    model, hist = fit_keras(builder, b["hp"], fit_idx, stop_idx, A_BY_EDGES[b["edges"]], X_final)
    test_probs[name] = model.predict(graph_inputs(test_idx, A_BY_EDGES[b["edges"]], X_final), verbose=0)
    histories[name], final_models[name] = hist, model
    print(f"{name:25s} {b['config']:28s} epochs {len(hist['loss']):3d}  params {model.count_params():7,d}  "
          f"{time.time() - t0:5.1f} s")

# Reference row, not a model: the most common training grade for the project's author type (NextWork or
# community), with no look at the content. A model has to beat this row to show it reads the project.
atype = meta["author_type"].values
type_grade = {t: int(np.bincount(y[train_idx][atype[train_idx] == t], minlength=N_CLASSES).argmax())
              for t in np.unique(atype[train_idx])}
overall_grade = int(np.bincount(y[train_idx], minlength=N_CLASSES).argmax())
test_probs["Author type only"] = np.eye(N_CLASSES)[[type_grade.get(t, overall_grade) for t in atype[test_idx]]]
print("Author type only:", {t: GRADES[g] for t, g in type_grade.items()})

for name in ["GCN", "GAT"]:
    plot_history(histories[name], f"{name}: training history"); plt.show()
