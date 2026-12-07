from sklearn.utils.class_weight import compute_class_weight

# One adjacency per edge setting; the embeddings are cached, so rebuilding is fast.
A_BY_EDGES = {("all", t): load_dataset(DATA_PATH, EMB_PATH, edges="all", sim_threshold=t,
                                          dup_threshold=DUP_THRESHOLD)[1]
              for t in SIM_THRESHOLDS}
A_BY_EDGES[("sequence", None)] = A_SEQ
for k, Ak in A_BY_EDGES.items():
    n_edges = (Ak[labeled].sum() - mask[labeled].sum()) / 2  # undirected, without self-loops
    print(f"edges={k[0]:8s} threshold={k[1]}: {n_edges / len(labeled):.1f} edges per project")


def class_weights(y_tr):
    present = np.unique(y_tr)
    w = compute_class_weight("balanced", classes=present, y=y_tr)
    return {int(c): float(v) for c, v in zip(present, w)}


def graph_inputs(idx, A_used, X_used):
    """Model inputs for the projects idx. X_used is X with the count features scaled (see scaled_X)."""
    return [X_used[idx], A_used[idx], mask[idx]]


def scaled_X(fit_idx):
    """Scale the 8 count features with statistics from the fitting graphs fit_idx only (no leakage)."""
    scaler = fit_count_scaler(X, mask, fit_idx)
    return scale_counts(X, mask, scaler), scaler


def fit_keras(builder, hp, tr, stop, A_used, X_used, epochs=300, batch_size=32, patience=15):
    """Build with seed 42, train on tr with class weights, early-stop on the loss of the separate set stop."""
    keras.utils.set_random_seed(SEED)
    model = builder(N_FEATURES, N_CLASSES, **hp)
    model.compile(optimizer=keras.optimizers.Adam(1e-3), loss="sparse_categorical_crossentropy",
                  metrics=["accuracy"])
    es = keras.callbacks.EarlyStopping(monitor="val_loss", patience=patience, restore_best_weights=True)
    hist = model.fit(graph_inputs(tr, A_used, X_used), y[tr],
                     validation_data=(graph_inputs(stop, A_used, X_used), y[stop]),
                     epochs=epochs, batch_size=batch_size, class_weight=class_weights(y[tr]),
                     callbacks=[es], verbose=0)
    return model, hist.history


def tfidf_proba(pipe, idx):
    """predict_proba with one column per grade, even when a grade was missing from the training fold."""
    p = pipe.predict_proba(meta["text"].iloc[idx].tolist())
    out = np.zeros((len(idx), N_CLASSES))
    out[:, pipe.classes_.astype(int)] = p
    return out


# Model registry: name -> (builder, hyperparameter grid, edge settings to try)
MODEL_SPECS = {
    "MLP (mean-pool)": (build_mlp, [dict()], [("sequence", None)]),     # ignores A
    "BiGRU (sequence)": (build_gru, [dict()], [("sequence", None)]),    # ignores A
    "GCN": (build_gcn, [dict(units=(128, 64)), dict(units=(64, 32))], [("all", t) for t in SIM_THRESHOLDS]),
    "GAT": (build_gat, [dict(units=32, heads=4)], [("all", t) for t in SIM_THRESHOLDS]),
    "GCN (seq. edges)": (build_gcn, [dict(units=(128, 64)), dict(units=(64, 32))], [("sequence", None)]),
}
