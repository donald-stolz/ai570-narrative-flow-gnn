"""Planted-signal check: can the models learn section ORDER, and do A and mask line up with the nodes?

Run: python -B test_planted_signal.py (exits 0 when all checks pass; CPU only, a few minutes).

Task: original projects (label A -> class 0) vs copies with their steps shuffled
(data/corrupt.shuffle_steps, label D -> class 1). A shuffle leaves the bag of section embeddings,
the section types and the mean position unchanged, so a masked-mean MLP sees the SAME pooled
vector for an original and its copy and must stay at chance; a GCN on sequence edges and a GRU
over the sections in order can tell them apart only if A and mask line up with the nodes.

Route 1, REAL TEXT: originals are ordered step subsets of the three fixture projects, built through
the real pipeline (graphs.load_dataset on a jsonl in a temp dir, embeddings cached there,
edges="sequence", count columns scaled on the training split). Each original and its copy share a
group; metrics.holdout_split keeps groups apart. Subsets of one fixture share sections, so this
shows order learning on held-out subsets, not on unseen projects. A leave-one-fixture-out run is
printed for information only (2 training projects are too few to assert on).

Route 2, FEATURE SPACE (synthetic): 16-d node features = the node's original position t/(n-1)
(a planted step number) times a fixed random direction, plus noise of sd 0.1; padded to 12 nodes
with 5-12 real nodes; copies permute the real rows. Order is planted by construction, with no text involved.
"""
import json
import math
import os
import sys
import tempfile
import time

os.environ["CUDA_VISIBLE_DEVICES"] = ""          # small models; CPU keeps the run deterministic
HERE = os.path.dirname(os.path.abspath(__file__))
PARTS = os.path.dirname(HERE)
for sub in ("gnn", "baselines", "data", "eval"):
    sys.path.insert(0, os.path.join(PARTS, sub))

import numpy as np
import keras

from gnn import build_gcn
from baselines import build_gru, build_mlp
from graphs import load_dataset, fit_count_scaler, scale_counts
from corrupt import shuffle_steps
from metrics import holdout_split, cv_folds

SEEDS = (0, 1, 2)
EPOCHS, BATCH = 60, 16
SUBSETS_PER_FIXTURE = 25
# Pass criteria on held-out accuracy (2 balanced classes, chance 0.5). GCN (sequence edges) and
# BiGRU: every split beats chance by a one-sided binomial test at P_CHANCE, and the mean over seeds
# is at least ORDER_MEAN_MIN. MLP: within MLP_MAX_DEV of 0.5 on every split (exactly 0.5 in
# practice, since an original and its copy have the same pooled input).
P_CHANCE = 0.01
ORDER_MEAN_MIN = 0.80
MLP_MAX_DEV = 0.05
BUILDERS = {"gcn": lambda f: build_gcn(f, 2), "gru": lambda f: build_gru(f, 2),
            "mlp": lambda f: build_mlp(f, 2)}


def fit_eval(name, X, A, M, y, tr, te, seed):
    keras.utils.set_random_seed(seed)
    model = BUILDERS[name](X.shape[-1])
    model.compile(optimizer=keras.optimizers.Adam(1e-3), loss="sparse_categorical_crossentropy",
                  metrics=["accuracy"])
    model.fit([X[tr], A[tr], M[tr]], y[tr], epochs=EPOCHS, batch_size=BATCH, verbose=0)
    p = model.predict([X[te], A[te], M[te]], verbose=0)
    return int((p.argmax(1) == y[te]).sum()), len(te)


def p_chance(correct, total):
    """One-sided binomial P(at least `correct` right out of `total`) under coin-flip guessing."""
    return sum(math.comb(total, k) for k in range(correct, total + 1)) / 2 ** total


def report(title, results, unit="split"):
    print(f"{title}:")
    for name, r in results.items():
        a = [c / t for c, t in r]
        print(f"  {name}: test accuracy per {unit} {np.round(a, 3).tolist()}  mean {np.mean(a):.3f}")


def run(title, X, A, M, y, splits):
    """Train every model on every (seed, train, test) split; return {model: [acc per split]}."""
    results = {name: [] for name in BUILDERS}
    for seed, tr, te in splits:
        for name in BUILDERS:
            results[name].append(fit_eval(name, X, A, M, y, tr, te, seed))
    report(title, results)
    return results


def check(route, results):
    for name in ("gcn", "gru"):
        acc = [c / t for c, t in results[name]]
        worst_p = max(p_chance(c, t) for c, t in results[name])
        assert worst_p < P_CHANCE and np.mean(acc) >= ORDER_MEAN_MIN, \
            (f"FAILED {route}: {name} does not learn step order: accuracies {acc}, "
             f"worst binomial p {worst_p:.2g}")
        print(f"  ok  {route}: {name} beats chance on every split (worst p {worst_p:.1e}), "
              f"mean {np.mean(acc):.3f} >= {ORDER_MEAN_MIN}")
    dev = max(abs(c / t - 0.5) for c, t in results["mlp"])
    assert dev <= MLP_MAX_DEV, f"FAILED {route}: mean-pool MLP beats chance, {results['mlp']}"
    print(f"  ok  {route}: mlp within {MLP_MAX_DEV} of chance (max |acc - 0.5| {dev:.3f})")


# ---------------------------------------------------------------- route 1: real text

def real_records(rng):
    """Originals (ordered step subsets of each fixture, >= 3 steps) and one shuffled copy each."""
    fixtures = os.path.join(PARTS, "fixtures")
    records = []
    for name in sorted(os.listdir(fixtures)):
        with open(os.path.join(fixtures, name, "project.json"), encoding="utf-8") as f:
            project = json.load(f)
        n = len(project["steps"])
        seen = set()
        while len(seen) < SUBSETS_PER_FIXTURE:
            k = int(rng.integers(3, n + 1))
            seen.add(tuple(sorted(rng.choice(n, size=k, replace=False).tolist())))
        for i, keep in enumerate(sorted(seen)):
            orig = dict(project, steps=[project["steps"][j] for j in keep])
            oid = f"{name}-{i:02d}"
            for rid, proj, grade in ((oid, orig, "A"), (oid + "-shuf", shuffle_steps(orig, rng), "D")):
                records.append({"id": rid, "title": rid, "url": "", "group": oid, "fixture": name,
                                "project": proj, "label": {"grade": grade, "source": "planted"}})
    return records


def real_route(tmp):
    rng = np.random.default_rng(42)
    records = real_records(rng)
    path = os.path.join(tmp, "projects.jsonl")
    with open(path, "w", encoding="utf-8") as f:
        for r in records:
            f.write(json.dumps(r) + "\n")
    # dup_threshold=None: subsets of one fixture are near duplicates by construction; the explicit
    # group still ties each original to its copy.
    X, A, M, y, groups, meta = load_dataset(path, os.path.join(tmp, "embeddings.npz"),
                                            edges="sequence", dup_threshold=None)
    y = (y == 3).astype(int)                                  # A -> 0, D -> 1
    print(f"real route: {len(y)} graphs, {len(set(groups))} groups, max_nodes {X.shape[1]}")

    # the shuffle really keeps the mean-pooled features: pooled X of original == pooled X of copy
    pooled = (X * M[..., None]).sum(1) / M.sum(1, keepdims=True)
    orig_idx = np.flatnonzero(y == 0)
    copy_of = {g: i for i, g in enumerate(groups) if y[i] == 1}
    gap = max(np.abs(pooled[i] - pooled[copy_of[groups[i]]]).max() for i in orig_idx)
    assert gap < 1e-5, f"FAILED shuffle changed the mean-pooled features by {gap}"
    print(f"  ok  original and shuffled copy have the same mean-pooled X (max |diff| {gap:.1e})")

    def scaled(tr):
        return scale_counts(X, M, fit_count_scaler(X, M, tr))

    results = {name: [] for name in BUILDERS}
    for seed in SEEDS:
        tr, te = holdout_split(y, groups, test_size=0.25, seed=seed)
        Xs = scaled(tr)
        for name in BUILDERS:
            results[name].append(fit_eval(name, Xs, A, M, y, tr, te, seed))
    report("real route, held-out subset groups (3 seeds)", results)
    check("real text", results)

    # information only: leave one fixture out (train on two projects, test on the third)
    fixture = np.array([r["fixture"] for r in records])
    lofo = {name: [] for name in BUILDERS}
    for tr, te in cv_folds(y, fixture, n_splits=3, seed=0):
        Xs = scaled(tr)
        for name in BUILDERS:
            lofo[name].append(fit_eval(name, Xs, A, M, y, tr, te, 0))
    report("real route, leave-one-fixture-out (information only, not asserted)", lofo, unit="fold")
    return results, lofo


# ---------------------------------------------------------------- route 2: synthetic feature space

def synthetic_route(n_pairs=120, max_nodes=12, dim=16):
    """Node t of n carries (t/(n-1)) * v + small noise, v a fixed random direction: a planted step
    number spread over all features (so input dropout cannot erase it). Copies permute the real
    rows, so the mean of every feature is unchanged."""
    rng = np.random.default_rng(7)
    v = rng.normal(size=dim)
    X = np.zeros((2 * n_pairs, max_nodes, dim), np.float32)
    A = np.zeros((2 * n_pairs, max_nodes, max_nodes), np.float32)
    M = np.zeros((2 * n_pairs, max_nodes), np.float32)
    y = np.tile([0, 1], n_pairs)
    groups = np.repeat(np.arange(n_pairs), 2).astype(str)
    for p in range(n_pairs):
        n = int(rng.integers(5, max_nodes + 1))
        rows = np.outer(np.arange(n) / (n - 1), v) + 0.1 * rng.normal(size=(n, dim))
        perm = np.arange(n)
        while np.array_equal(perm, np.arange(n)):
            perm = rng.permutation(n)
        idx = np.arange(n)
        for g, r in ((2 * p, rows), (2 * p + 1, rows[perm])):
            X[g, :n] = r
            M[g, :n] = 1.0
            A[g, idx, idx] = 1.0
            A[g, idx[:-1], idx[1:]] = A[g, idx[1:], idx[:-1]] = 1.0
    splits = [(seed, *holdout_split(y, groups, test_size=0.25, seed=seed)) for seed in SEEDS]
    results = run("synthetic route, held-out pairs (3 seeds)", X, A, M, y, splits)
    check("synthetic", results)
    return results


if __name__ == "__main__":
    t0 = time.time()
    with tempfile.TemporaryDirectory(prefix="planted_") as tmp:
        real_route(tmp)
    synthetic_route()
    print(f"\nAll planted-signal checks passed in {time.time() - t0:.0f} s")
