"""Evaluation helpers for the narrative-flow grader: metrics, splits and plots.

Self-contained (numpy, pandas, scikit-learn, matplotlib, networkx); no imports from other parts.
Grades are encoded 0 = A, 1 = B, 2 = C, 3 = D. The binary task flags C or D (y >= 2).
"""

import re

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.patches import PathPatch
from matplotlib.path import Path as MplPath  # aliased: the notebook uses pathlib.Path
import networkx as nx
from sklearn.metrics import (
    accuracy_score, cohen_kappa_score, confusion_matrix, f1_score,
    precision_score, recall_score, roc_auc_score, roc_curve,
)
from sklearn.model_selection import StratifiedGroupKFold

_GRADE_NAMES = ["A", "B", "C", "D"]


def _class_names(n_classes):
    return [_GRADE_NAMES[i] if i < len(_GRADE_NAMES) else str(i) for i in range(n_classes)]


# ---------------------------------------------------------------------------------------------
# Metrics
# ---------------------------------------------------------------------------------------------

def evaluate(y_true, y_prob, n_classes=4):
    """Score 4-class grade predictions.

    y_true: (n,) int labels 0..n_classes-1. y_prob: (n, n_classes) class probabilities;
    the prediction is the argmax.

    Returns a dict:
      accuracy     exact-grade accuracy.
      within_one   share of predictions with |pred - true| <= 1.
      macro_f1     unweighted mean F1 over the classes present in y_true or in the predictions
                   (classes absent from both are left out, so a perfect model scores 1.0 even
                   when a test set lacks a grade); zero_division=0.
      qwk          quadratic weighted kappa (sklearn cohen_kappa_score, weights="quadratic",
                   labels=range(n_classes) so the distance between grades never shrinks when a
                   grade is missing). None when undefined (e.g. every true and predicted label is
                   the same single class).
      recall_per_class  {"A": .., "B": .., ...}; None for a class with no true examples.
      cd_recall    share of true C/D projects predicted as C or D (the merged low group);
                   None when there are no true C/D projects.
      confusion    n_classes x n_classes list of lists, rows = true, cols = predicted.
      support      {"A": count, ...} of true labels.
    """
    y_true = np.asarray(y_true).astype(int).ravel()
    y_prob = np.asarray(y_prob, dtype=float)
    assert y_prob.ndim == 2 and y_prob.shape == (len(y_true), n_classes), \
        f"y_prob must be (n, {n_classes}), got {y_prob.shape}"
    assert len(y_true) > 0, "empty evaluation set"
    assert y_true.min() >= 0 and y_true.max() < n_classes, "y_true outside 0..n_classes-1"
    y_pred = y_prob.argmax(axis=1)
    labels = list(range(n_classes))
    names = _class_names(n_classes)

    present = sorted(set(y_true.tolist()) | set(y_pred.tolist()))
    macro_f1 = f1_score(y_true, y_pred, labels=present, average="macro", zero_division=0)

    if len(set(y_true.tolist()) | set(y_pred.tolist())) < 2:
        qwk = None  # kappa is 0/0 with a single class on both sides
    else:
        qwk = float(cohen_kappa_score(y_true, y_pred, weights="quadratic", labels=labels))
        if not np.isfinite(qwk):
            qwk = None

    cm = confusion_matrix(y_true, y_pred, labels=labels)
    support = {names[k]: int((y_true == k).sum()) for k in labels}
    recall_per_class = {}
    for k in labels:
        n_k = support[names[k]]
        recall_per_class[names[k]] = float(cm[k, k] / n_k) if n_k > 0 else None

    cd_true = y_true >= 2
    cd_recall = float((y_pred[cd_true] >= 2).mean()) if cd_true.any() else None

    return {
        "accuracy": float(accuracy_score(y_true, y_pred)),
        "within_one": float((np.abs(y_pred - y_true) <= 1).mean()),
        "macro_f1": float(macro_f1),
        "qwk": qwk,
        "recall_per_class": recall_per_class,
        "cd_recall": cd_recall,
        "confusion": cm.tolist(),
        "support": support,
    }


def evaluate_binary(y_true, y_prob, threshold=0.5):
    """Score the secondary task: pass (A/B) vs flag (C/D).

    y_true: (n,) grade labels 0..3; the true flag is y_true >= 2.
    y_prob: (n, 4) class probabilities; the flag score is P(C) + P(D), flagged when >= threshold.

    Returns precision, recall, f1 (flag = positive class, zero_division=0), roc_auc (None when
    only one class is present), fpr, tpr, thresholds (ROC curve as lists; None when only one class
    is present), plus threshold and support {"pass": n, "flag": n}.
    """
    y_true = np.asarray(y_true).astype(int).ravel()
    y_prob = np.asarray(y_prob, dtype=float)
    assert y_prob.ndim == 2 and y_prob.shape[0] == len(y_true) and y_prob.shape[1] >= 4, \
        f"y_prob must be (n, 4), got {y_prob.shape}"
    flag = (y_true >= 2).astype(int)
    score = y_prob[:, 2] + y_prob[:, 3]
    pred = (score >= threshold).astype(int)

    out = {
        "precision": float(precision_score(flag, pred, zero_division=0)),
        "recall": float(recall_score(flag, pred, zero_division=0)),
        "f1": float(f1_score(flag, pred, zero_division=0)),
        "roc_auc": None, "fpr": None, "tpr": None, "thresholds": None,
        "threshold": float(threshold),
        "support": {"pass": int((flag == 0).sum()), "flag": int((flag == 1).sum())},
    }
    if len(np.unique(flag)) == 2:
        fpr, tpr, thr = roc_curve(flag, score)
        out.update(roc_auc=float(roc_auc_score(flag, score)),
                   fpr=fpr.tolist(), tpr=tpr.tolist(), thresholds=thr.tolist())
    return out


# ---------------------------------------------------------------------------------------------
# Splits
# ---------------------------------------------------------------------------------------------

def _check_split_inputs(y, groups):
    y = np.asarray(y).astype(int).ravel()
    groups = np.asarray(groups).ravel()
    assert len(y) == len(groups), "y and groups differ in length"
    assert (y >= 0).all(), "pass labeled rows only (y >= 0)"
    return y, groups


def _assert_disjoint_groups(groups, a_idx, b_idx):
    shared = set(groups[a_idx].tolist()) & set(groups[b_idx].tolist())
    assert not shared, f"groups span both sides of a split: {sorted(shared)[:5]}"


def holdout_split(y, groups, test_size=0.2, seed=42):
    """One stratified, grouped hold-out split.

    Uses StratifiedGroupKFold(n_splits=round(1/test_size), shuffle=True, random_state=seed) and
    takes its first fold as the test set, so the test share is about test_size and no group
    (e.g. same-title or near-duplicate records) spans train and test.
    Returns (train_idx, test_idx), sorted int arrays indexing y.
    """
    y, groups = _check_split_inputs(y, groups)
    n_splits = int(round(1 / test_size))
    assert n_splits >= 2, "test_size must be <= 0.5"
    sgkf = StratifiedGroupKFold(n_splits=n_splits, shuffle=True, random_state=seed)
    train_idx, test_idx = next(iter(sgkf.split(np.zeros(len(y)), y, groups)))
    train_idx, test_idx = np.sort(train_idx), np.sort(test_idx)
    _assert_disjoint_groups(groups, train_idx, test_idx)
    return train_idx, test_idx


def cv_folds(y, groups, n_splits=5, seed=42):
    """Stratified, grouped k-fold: list of (train_idx, val_idx), indices into y.

    StratifiedGroupKFold(n_splits, shuffle=True, random_state=seed). To cross-validate inside a
    training set, pass y[train_idx], groups[train_idx] and map back with train_idx[fold_idx].
    """
    y, groups = _check_split_inputs(y, groups)
    sgkf = StratifiedGroupKFold(n_splits=n_splits, shuffle=True, random_state=seed)
    folds = []
    for tr, va in sgkf.split(np.zeros(len(y)), y, groups):
        tr, va = np.sort(tr), np.sort(va)
        _assert_disjoint_groups(groups, tr, va)
        folds.append((tr, va))
    return folds


# ---------------------------------------------------------------------------------------------
# Plots (static figures sized for a letter-width PDF export)
# ---------------------------------------------------------------------------------------------

# Validated categorical order (blue, orange, aqua, yellow, magenta, green, violet, red); a model
# keeps its slot by position, so pass models in the same order to every plot.
_SERIES = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2", "#ec4647"]
_INK = "#191919"
_INK2 = "#666666"
_GRID = "#e7e7e7"
_AXIS = "#c2c2c2"
_BLUES = LinearSegmentedColormap.from_list(
    "nf_blues", ["#f3f8fe", "#cce3fd", "#84b9f3", "#338ced", "#2370cd", "#1757ac", "#0e3d7e"])

_RC = {
    "font.size": 10, "axes.titlesize": 12, "axes.labelsize": 10.5,
    "xtick.labelsize": 9.5, "ytick.labelsize": 9.5, "legend.fontsize": 9.5,
    "axes.edgecolor": _AXIS, "axes.labelcolor": _INK2, "axes.titlecolor": _INK,
    "xtick.color": _INK2, "ytick.color": _INK2, "text.color": _INK,
    "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": False, "grid.color": _GRID, "grid.linewidth": 0.8, "grid.linestyle": "-",
    "legend.frameon": False, "figure.facecolor": "white", "axes.facecolor": "white",
    "savefig.dpi": 150, "savefig.bbox": "tight",
}


def _color(i):
    return _SERIES[i % len(_SERIES)]


def plot_confusion(cm, title="Confusion matrix", class_names=None):
    """Heatmap of a confusion matrix (rows = true grade, columns = predicted grade).

    Cells are shaded by row share (recall view, so a rare grade's row is as readable as a common
    one) and print the count with the row percentage. Returns the Figure.
    """
    cm = np.asarray(cm, dtype=float)
    k = cm.shape[0]
    names = class_names or _class_names(k)
    row = cm.sum(axis=1, keepdims=True)
    share = np.divide(cm, row, out=np.zeros_like(cm), where=row > 0)
    with plt.rc_context(_RC):
        fig, ax = plt.subplots(figsize=(5.6, 4.6))
        im = ax.imshow(share, cmap=_BLUES, vmin=0, vmax=1)
        for i in range(k):
            for j in range(k):
                txt = f"{int(cm[i, j])}"
                if row[i, 0] > 0:
                    txt += f"\n{share[i, j]:.0%}"
                ax.text(j, i, txt, ha="center", va="center", fontsize=10,
                        color="white" if share[i, j] >= 0.5 else _INK)
        ax.set_xticks(range(k), names)
        ax.set_yticks(range(k), names)
        ax.set_xlabel("Predicted grade")
        ax.set_ylabel("True grade")
        ax.set_title(title, loc="left")
        for s in ax.spines.values():
            s.set_visible(False)
        ax.tick_params(length=0)
        cb = fig.colorbar(im, ax=ax, fraction=0.046, pad=0.04)
        cb.set_label("Share of true grade (row %)")
        cb.outline.set_visible(False)
        cb.ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{v:.0%}"))
        fig.tight_layout()
    return fig


def plot_roc(results, title="Pass (A/B) vs flag (C/D): ROC on the test set"):
    """ROC curves for the binary task. results: {model name: evaluate_binary dict}.

    Models without a curve (only one class present) are listed in the legend as "AUC n/a".
    Returns the Figure.
    """
    with plt.rc_context(_RC):
        fig, ax = plt.subplots(figsize=(6, 5))
        ax.plot([0, 1], [0, 1], color=_AXIS, lw=1, ls="--", label="Chance (AUC 0.50)")
        for i, (name, r) in enumerate(results.items()):
            if r.get("fpr") is None:
                ax.plot([], [], color=_color(i), lw=2, label=f"{name} (AUC n/a)")
                continue
            ax.plot(r["fpr"], r["tpr"], color=_color(i), lw=2, solid_joinstyle="round",
                    solid_capstyle="round", label=f"{name} (AUC {r['roc_auc']:.2f})")
        ax.set_xlim(-0.01, 1.01)
        ax.set_ylim(-0.01, 1.01)
        ax.set_aspect("equal")
        ax.grid(True)
        ax.set_axisbelow(True)
        ax.set_xlabel("False positive rate (A/B flagged)")
        ax.set_ylabel("True positive rate (C/D flagged)")
        ax.set_title(title, loc="left")
        ax.legend(loc="lower right")
        fig.tight_layout()
    return fig


def _find_key(hist, kind, val):
    prefix = "val_" if val else ""
    if kind == "loss":
        return prefix + "loss" if prefix + "loss" in hist else None
    for key in hist:
        if val == key.startswith("val_") and "acc" in key:
            return key
    return None


def plot_history(history_dict, title="Training history"):
    """Loss and accuracy per epoch, train and validation, on two panels.

    history_dict: keras History.history (a History object also works). Accuracy is the first key
    containing "acc" (e.g. "accuracy", "sparse_categorical_accuracy"). Returns the Figure.
    """
    hist = getattr(history_dict, "history", history_dict)
    with plt.rc_context(_RC):
        fig, axes = plt.subplots(1, 2, figsize=(8, 3.8))
        for ax, kind, label in [(axes[0], "loss", "Loss"), (axes[1], "acc", "Accuracy")]:
            for val, color, name in [(False, _color(0), "Train"), (True, _color(1), "Validation")]:
                key = _find_key(hist, kind, val)
                if key is None:
                    continue
                vals = np.asarray(hist[key], dtype=float)
                epochs = np.arange(1, len(vals) + 1)
                ax.plot(epochs, vals, color=color, lw=2, label=name)
                ax.plot(epochs[-1], vals[-1], "o", ms=6, color=color, mec="white", mew=1.5)
            ax.set_xlabel("Epoch")
            ax.set_ylabel(label)
            ax.grid(True, axis="y")
            ax.set_axisbelow(True)
            ax.xaxis.set_major_locator(plt.MaxNLocator(integer=True))
        axes[1].yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{v:.0%}"))
        handles, labels = axes[0].get_legend_handles_labels()
        if not handles:
            handles, labels = axes[1].get_legend_handles_labels()
        fig.suptitle(title, x=0.01, ha="left", fontsize=12, color=_INK)
        fig.legend(handles, labels, loc="upper right", ncol=2, bbox_to_anchor=(0.99, 1.0))
        fig.tight_layout(rect=(0, 0, 1, 0.93))
    return fig


_METRICS = [("accuracy", "Accuracy"), ("within_one", "Within one grade"),
            ("macro_f1", "Macro-F1"), ("qwk", "QWK"), ("cd_recall", "C/D recall")]


def plot_model_comparison(df, title="Model comparison", ylabel="Score"):
    """Grouped bar chart: one group per metric, one bar per model.

    df: one row per model, with metric columns among accuracy, within_one, macro_f1, qwk,
    cd_recall, and optionally <metric>_std columns (drawn as +/- 1 SD error bars, e.g. across CV
    folds). Model names come from a "model" column if present, else the index. Bar colour follows
    row order. Returns the Figure.
    """
    df = df.copy()
    names = df["model"].astype(str).tolist() if "model" in df.columns else [str(i) for i in df.index]
    metrics = [(m, lab) for m, lab in _METRICS if m in df.columns]
    assert metrics, "df has none of the metric columns"
    n_models = len(names)
    with plt.rc_context(_RC):
        fig, ax = plt.subplots(figsize=(min(8.0, 3.2 + 1.0 * len(metrics)), 4.6))
        group_w = 0.8
        w = min(group_w / n_models, 0.16)
        group_w = w * n_models
        x = np.arange(len(metrics))
        lo = 0.0
        for i, name in enumerate(names):
            vals = np.array([df[m].iloc[i] for m, _ in metrics], dtype=float)
            errs = np.array([df[m + "_std"].iloc[i] if m + "_std" in df.columns else np.nan
                             for m, _ in metrics], dtype=float)
            pos = x - group_w / 2 + w * (i + 0.5)
            ax.bar(pos, np.nan_to_num(vals), width=w * 0.88, color=_color(i), label=name,
                   edgecolor="white", linewidth=0, zorder=2)
            if np.isfinite(errs).any():
                ax.errorbar(pos, np.nan_to_num(vals), yerr=np.where(np.isfinite(errs), errs, 0),
                            fmt="none", ecolor=_INK2, elinewidth=1, capsize=2.5, zorder=3)
            lo = min(lo, np.nanmin(vals - np.nan_to_num(errs)) if np.isfinite(vals).any() else 0)
        ax.axhline(0, color=_AXIS, lw=1, zorder=1)
        ax.set_xticks(x, [lab for _, lab in metrics])
        ax.set_ylim(min(0, lo - 0.05), 1.05)
        ax.set_ylabel(ylabel)
        ax.grid(True, axis="y")
        ax.set_axisbelow(True)
        ax.tick_params(axis="x", length=0)
        ax.spines["bottom"].set_visible(False)
        ax.set_title(title, loc="left")
        ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.09), ncol=min(n_models, 3),
                  handlelength=1.2, columnspacing=1.6)
        fig.tight_layout()
    return fig


def _short(label, n=22):
    label = re.sub(r"^\s*Step\s+(\d+)\s*[:.\-]\s*", r"\1. ", str(label))
    return label if len(label) <= n else label[: n - 1].rstrip() + "…"


def draw_project_graph(section_names, A, mask=None, node_weights=None, title=None, max_label=22):
    """Draw one project's section graph as an arc diagram.

    Nodes sit left to right in section order. Sequence edges (|i - j| == 1) are solid straight
    lines; every other edge (intro <-> conclusion, similarity) is a dashed arc above the line.
    Self-loops are not drawn. A: (max_nodes, max_nodes) adjacency; mask: (max_nodes,) with real
    nodes first (default: all rows whose name is given). node_weights (e.g. attention), when
    given, sets node colour and size with a colour bar. Labels shorten "Step 3: Title" to
    "3. Title" and are truncated to max_label characters.
    Returns the Figure.
    """
    A = np.asarray(A, dtype=float)
    n = int(np.asarray(mask).sum()) if mask is not None else len(section_names)
    assert n == len(section_names), f"{len(section_names)} names for {n} real nodes"
    A = A[:n, :n]
    G = nx.Graph()
    G.add_nodes_from(range(n))
    for i in range(n):
        for j in range(i + 1, n):
            if A[i, j] != 0 or A[j, i] != 0:
                G.add_edge(i, j)
    seq = [(i, j) for i, j in G.edges() if abs(i - j) == 1]
    other = [(min(i, j), max(i, j)) for i, j in G.edges() if abs(i - j) > 1]
    pos = {i: (float(i), 0.0) for i in range(n)}

    # Arcs are quadratic Beziers in data units, so their height (0.2 per node spanned) sets the
    # y-range and the figure height, independent of the figure's aspect.
    peak = 0.2 * max((j - i for i, j in other), default=0)
    width = min(8.0, max(5.0, 0.55 * n + 1.5))
    height = min(5.2, 2.6 + 0.8 * peak)
    with plt.rc_context(_RC):
        fig, ax = plt.subplots(figsize=(width, height))
        nx.draw_networkx_edges(G, pos, edgelist=seq, ax=ax, width=2, edge_color=_INK2)
        for i, j in other:
            h = 0.2 * (j - i)
            arc = MplPath([(i, 0.0), ((i + j) / 2, 2 * h), (j, 0.0)],
                       [MplPath.MOVETO, MplPath.CURVE3, MplPath.CURVE3])
            ax.add_patch(PathPatch(arc, fill=False, edgecolor=_color(1), lw=1.3, ls="--",
                                   capstyle="round", zorder=1))
        if node_weights is not None:
            w = np.asarray(node_weights, dtype=float).ravel()[:n]
            lo, hi = float(np.nanmin(w)), float(np.nanmax(w))
            norm = (w - lo) / (hi - lo) if hi > lo else np.full(n, 0.5)
            sizes = 220 + 480 * norm
            max_size = float(sizes.max())
            nodes = nx.draw_networkx_nodes(G, pos, ax=ax, node_color=w, cmap=_BLUES,
                                           vmin=lo, vmax=hi, node_size=sizes,
                                           edgecolors=_color(0), linewidths=1.2)
            cb = fig.colorbar(nodes, ax=ax, orientation="vertical", fraction=0.03, pad=0.01)
            cb.set_label("Node weight")
            cb.outline.set_visible(False)
        else:
            max_size = 320.0
            nx.draw_networkx_nodes(G, pos, ax=ax, node_color=_color(0), node_size=max_size,
                                   edgecolors="white", linewidths=2)
        for i, name in enumerate(section_names):
            ax.annotate(_short(name, max_label), xy=(i, 0), xytext=(4, -(np.sqrt(max_size) / 2 + 5)),
                        textcoords="offset points", rotation=40, ha="right", va="top",
                        rotation_mode="anchor", fontsize=9, color=_INK)
        ax.set_xlim(-0.8, n - 0.2)
        ax.set_ylim(-0.3, max(0.3, peak + 0.15))
        ax.axis("off")
        handles = [plt.Line2D([], [], color=_INK2, lw=2, label="Sequence edge")]
        if other:
            handles.append(plt.Line2D([], [], color=_color(1), lw=1.3, ls="--",
                                      label="Intro-conclusion / similarity edge"))
        ax.legend(handles=handles, loc="lower left", bbox_to_anchor=(0, 1.0), ncol=2,
                  borderaxespad=0.1)
        if title:
            ax.set_title(title, loc="left", pad=24)
        fig.tight_layout()
    return fig
