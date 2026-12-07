"""Plain-assert tests for metrics.py on made-up inputs.

Run: MPLBACKEND=Agg python test_metrics.py   (exits 0 when every check passes)
"""

import os
import tempfile
import warnings

import numpy as np
import pandas as pd
import matplotlib
import matplotlib.pyplot as plt
from sklearn.metrics import cohen_kappa_score

from metrics import (
    evaluate, evaluate_binary, holdout_split, cv_folds,
    plot_confusion, plot_roc, plot_history, plot_model_comparison, draw_project_graph,
)

OUT = os.path.join(tempfile.gettempdir(), "metrics_test")
os.makedirs(OUT, exist_ok=True)


def one_hot(pred, k=4, p=0.85):
    """Probabilities whose argmax is pred."""
    pred = np.asarray(pred)
    prob = np.full((len(pred), k), (1 - p) / (k - 1))
    prob[np.arange(len(pred)), pred] = p
    return prob


def close(a, b, tol=1e-9):
    return abs(a - b) <= tol


# --- evaluate: perfect predictions -----------------------------------------------------------
y = np.array([0, 0, 1, 1, 2, 2, 3, 3, 0, 1])
r = evaluate(y, one_hot(y))
for key in ["accuracy", "within_one", "macro_f1", "qwk", "cd_recall"]:
    assert close(r[key], 1.0), (key, r[key])
assert all(close(v, 1.0) for v in r["recall_per_class"].values()), r["recall_per_class"]
assert r["support"] == {"A": 3, "B": 3, "C": 2, "D": 2}, r["support"]
assert r["confusion"] == np.diag([3, 3, 2, 2]).tolist(), r["confusion"]
print("perfect predictions: ok")

# --- evaluate: hand-computed case ------------------------------------------------------------
# true: A A B B C C D D
# pred: A B B D C B C A
# exact: 0,2,4 -> 3/8. |diff|: 0 1 0 2 0 1 1 3 -> within one: 6/8 = 0.75.
# true C/D = indices 4..7, preds C B C A -> 2 of 4 in {C, D} -> cd_recall 0.5.
# recall: A 1/2, B 1/2, C 1/2 (index 4), D 0/2.
yt = np.array([0, 0, 1, 1, 2, 2, 3, 3])
yp = np.array([0, 1, 1, 3, 2, 1, 2, 0])
r = evaluate(yt, one_hot(yp))
assert close(r["accuracy"], 3 / 8), r["accuracy"]
assert close(r["within_one"], 0.75), r["within_one"]
assert close(r["cd_recall"], 0.5), r["cd_recall"]
assert r["recall_per_class"] == {"A": 0.5, "B": 0.5, "C": 0.5, "D": 0.0}, r["recall_per_class"]
assert close(r["qwk"], cohen_kappa_score(yt, yp, weights="quadratic", labels=[0, 1, 2, 3]))
assert sum(map(sum, r["confusion"])) == 8
print("hand-computed case: ok")

# --- evaluate: QWK matches sklearn on random data --------------------------------------------
rng = np.random.default_rng(0)
yt = rng.integers(0, 4, 200)
prob = rng.dirichlet(np.ones(4), 200)
r = evaluate(yt, prob)
ref = cohen_kappa_score(yt, prob.argmax(1), weights="quadratic")
assert close(r["qwk"], ref), (r["qwk"], ref)
print("QWK vs sklearn: ok")

# --- evaluate: missing classes do not crash --------------------------------------------------
with warnings.catch_warnings():
    warnings.simplefilter("error")  # no sklearn warnings leak out either
    # no D in y_true or predictions
    yt = np.array([0, 0, 1, 2, 2, 1])
    r = evaluate(yt, one_hot(yt))
    assert r["recall_per_class"]["D"] is None and r["support"]["D"] == 0
    assert close(r["macro_f1"], 1.0) and close(r["qwk"], 1.0)
    assert len(r["confusion"]) == 4 and all(len(row) == 4 for row in r["confusion"])
    # QWK keeps the A..D distances when B is absent: matches sklearn with labels=range(4)
    yt = np.array([0, 0, 2, 3, 3, 2])
    yp = np.array([0, 2, 2, 3, 0, 3])
    r = evaluate(yt, one_hot(yp))
    assert close(r["qwk"], cohen_kappa_score(yt, yp, weights="quadratic", labels=[0, 1, 2, 3]))
    assert r["recall_per_class"]["B"] is None
    # no C/D at all -> cd_recall None
    yt = np.array([0, 1, 1, 0])
    r = evaluate(yt, one_hot(np.array([0, 2, 1, 1])))
    assert r["cd_recall"] is None and r["recall_per_class"]["C"] is None
    # a single class everywhere -> qwk undefined (None), the rest still defined
    yt = np.zeros(5, dtype=int)
    r = evaluate(yt, one_hot(yt))
    assert r["qwk"] is None and close(r["accuracy"], 1.0) and close(r["macro_f1"], 1.0)
print("missing classes: ok")

# --- evaluate_binary --------------------------------------------------------------------------
yt = np.array([0, 1, 2, 3, 0, 3])
prob = np.array([
    [0.7, 0.2, 0.05, 0.05],  # A, score 0.10 -> pass  (TN)
    [0.2, 0.5, 0.20, 0.10],  # B, score 0.30 -> pass  (TN)
    [0.1, 0.2, 0.40, 0.30],  # C, score 0.70 -> flag  (TP)
    [0.3, 0.3, 0.20, 0.20],  # D, score 0.40 -> pass  (FN)
    [0.2, 0.2, 0.30, 0.30],  # A, score 0.60 -> flag  (FP)
    [0.0, 0.1, 0.10, 0.80],  # D, score 0.90 -> flag  (TP)
])
rb = evaluate_binary(yt, prob)
assert close(rb["precision"], 2 / 3) and close(rb["recall"], 2 / 3) and close(rb["f1"], 2 / 3), rb
# AUC by pairs: flag scores {.7,.4,.9} vs pass {.1,.3,.6}: 8 of 9 pairs ranked right
assert close(rb["roc_auc"], 8 / 9), rb["roc_auc"]
assert rb["support"] == {"pass": 3, "flag": 3}
assert len(rb["fpr"]) == len(rb["tpr"]) == len(rb["thresholds"])
rb_one = evaluate_binary(np.array([0, 1, 0]), one_hot(np.array([0, 1, 2])))
assert rb_one["roc_auc"] is None and rb_one["fpr"] is None
assert close(rb_one["precision"], 0.0) and close(rb_one["recall"], 0.0)
rb_perfect = evaluate_binary(np.array([0, 1, 2, 3]), one_hot(np.array([0, 1, 2, 3])))
assert close(rb_perfect["roc_auc"], 1.0) and close(rb_perfect["f1"], 1.0)
print("evaluate_binary: ok")

# --- splits -----------------------------------------------------------------------------------
# 60 source projects, each with 1-3 rows (copies share the group), labels skewed toward A/B.
rows_y, rows_g = [], []
for g in range(60):
    grade = [0, 0, 0, 1, 1, 1, 2, 3][g % 8]
    for c in range(1 + g % 3):
        rows_y.append(min(3, grade + c))  # corrupted copies drop a grade
        rows_g.append(f"proj-{g:02d}")
y = np.array(rows_y)
groups = np.array(rows_g)
n = len(y)

tr, te = holdout_split(y, groups, test_size=0.2, seed=42)
assert len(np.intersect1d(tr, te)) == 0
assert np.array_equal(np.sort(np.concatenate([tr, te])), np.arange(n))
assert not set(groups[tr]) & set(groups[te])
assert 0.1 < len(te) / n < 0.3, len(te) / n
assert set(y[te]) == {0, 1, 2, 3}, "stratification keeps every grade in the test set"
tr2, te2 = holdout_split(y, groups, test_size=0.2, seed=42)
assert np.array_equal(tr, tr2) and np.array_equal(te, te2), "same seed, same split"
_, te3 = holdout_split(y, groups, test_size=0.2, seed=7)
assert not np.array_equal(te, te3), "a different seed gives a different split"

folds = cv_folds(y[tr], groups[tr], n_splits=5, seed=42)
assert len(folds) == 5
all_val = np.concatenate([va for _, va in folds])
assert np.array_equal(np.sort(all_val), np.arange(len(tr))), "every index validated exactly once"
for f_tr, f_va in folds:
    assert len(np.intersect1d(f_tr, f_va)) == 0
    assert np.array_equal(np.sort(np.concatenate([f_tr, f_va])), np.arange(len(tr)))
    assert not set(groups[tr][f_tr]) & set(groups[tr][f_va])
folds2 = cv_folds(y[tr], groups[tr], n_splits=5, seed=42)
assert all(np.array_equal(a[1], b[1]) for a, b in zip(folds, folds2))

try:
    holdout_split(np.array([0, 1, -1]), np.array(["a", "b", "c"]))
    raise SystemExit("unlabeled rows were accepted")
except AssertionError:
    pass
print("splits: ok")

# --- plots ------------------------------------------------------------------------------------
def check_fig(fig, name):
    assert isinstance(fig, matplotlib.figure.Figure), name
    path = os.path.join(OUT, name)
    fig.savefig(path, dpi=150, bbox_inches="tight")
    assert os.path.getsize(path) > 5000, path
    plt.close(fig)
    print("  saved", path)


cm = [[18, 4, 1, 0], [5, 14, 3, 1], [1, 3, 7, 2], [0, 1, 2, 5]]
check_fig(plot_confusion(cm, "GCN: test-set confusion matrix"), "confusion.png")
check_fig(plot_confusion([[3, 1, 0, 0], [0, 2, 0, 0], [0, 0, 0, 0], [0, 0, 1, 1]],
                         "Confusion with an empty C row"), "confusion_missing.png")

rng = np.random.default_rng(1)
yt = rng.integers(0, 4, 120)
roc_in = {}
for name, noise in [("TF-IDF + LR", 1.6), ("Mean-pool MLP", 1.2), ("GRU", 0.9), ("GCN", 0.6)]:
    logits = rng.normal(0, noise, (120, 4))
    logits[np.arange(120), yt] += 1.5
    p = np.exp(logits) / np.exp(logits).sum(1, keepdims=True)
    roc_in[name] = evaluate_binary(yt, p)
roc_in["One-class run"] = rb_one
check_fig(plot_roc(roc_in), "roc.png")

ep = np.arange(1, 31)
history = {"loss": list(1.3 * np.exp(-ep / 10) + 0.3), "val_loss": list(1.2 * np.exp(-ep / 12) + 0.5 + 0.004 * ep),
           "accuracy": list(0.95 - 0.6 * np.exp(-ep / 8)), "val_accuracy": list(0.78 - 0.5 * np.exp(-ep / 7))}
check_fig(plot_history(history, "GCN training history (made-up)"), "history.png")
check_fig(plot_history({"loss": [1.0, 0.8, 0.7], "accuracy": [0.4, 0.5, 0.6]}, "Train only"),
          "history_train_only.png")

df = pd.DataFrame({
    "model": ["TF-IDF + LR", "Mean-pool MLP", "GRU", "GCN (sequence)", "GCN (all edges)", "GAT"],
    "accuracy": [0.52, 0.58, 0.61, 0.63, 0.66, 0.67],
    "within_one": [0.83, 0.88, 0.90, 0.91, 0.93, 0.93],
    "macro_f1": [0.45, 0.51, 0.55, 0.57, 0.61, 0.62],
    "qwk": [0.48, 0.56, 0.62, 0.64, 0.69, 0.70],
    "cd_recall": [0.40, 0.52, 0.60, 0.63, 0.71, 0.73],
})
for m in ["accuracy", "within_one", "macro_f1", "qwk", "cd_recall"]:
    df[m + "_std"] = 0.03 + 0.02 * rng.random(len(df))
check_fig(plot_model_comparison(df, "Model comparison (made-up, CV mean +/- SD)"), "model_comparison.png")
check_fig(plot_model_comparison(df[["model", "accuracy", "qwk"]].iloc[:3].set_index("model")),
          "model_comparison_small.png")

names = ["Intro", "Step 1: Launch and connect to an EC2 instance",
         "Step 2: Launch an EKS cluster (and get an error)", "Step 3: Launch an EKS cluster for real",
         "Step 4: Track how AWS creates your cluster", "Step 5: Access EKS from the console",
         "Secret mission", "Mission accomplished"]
n_real, pad = len(names), 11
A = np.zeros((pad, pad))
for i in range(n_real):
    A[i, i] = 1
    if i + 1 < n_real:
        A[i, i + 1] = A[i + 1, i] = 1
for i, j in [(0, 7), (2, 3), (1, 4), (3, 5), (2, 6)]:
    A[i, j] = A[j, i] = 1
mask = np.r_[np.ones(n_real), np.zeros(pad - n_real)]
check_fig(draw_project_graph(names, A, mask=mask, title="Section graph (made-up edges)"), "graph.png")
att = np.r_[rng.random(n_real), np.zeros(pad - n_real)]
check_fig(draw_project_graph(names, A, mask=mask, node_weights=att,
                             title="Section graph with attention weights"), "graph_attention.png")
A_seq = np.eye(4) + np.eye(4, k=1) + np.eye(4, k=-1)
check_fig(draw_project_graph(["Intro", "Step 1", "Step 2", "Mission accomplished"], A_seq), "graph_seq_only.png")

print("ALL TESTS PASSED")
