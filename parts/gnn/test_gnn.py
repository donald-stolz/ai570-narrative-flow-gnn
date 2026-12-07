"""Smoke and correctness tests for gnn.py. Run: python test_gnn.py (exits 0 when all pass).

Exact-value checks (a)-(e), (g), (i) run on the CPU so TensorFloat-32 matmuls on the GPU do not blur
the 1e-5 tolerances; (f) runs on the default device and (h) explicitly on the GPU.
"""
import os
import tempfile
import time

import numpy as np
import tensorflow as tf
import keras
from keras import layers

from gnn import (GraphConv, GraphAttention, MaskedReadout, build_gcn, build_gat,
                 attention_model, get_attention)

N_FEATURES, N_CLASSES = 398, 4
SAVE_DIR = tempfile.mkdtemp(prefix="gnn_test_")
CPU = "/CPU:0"
rng = np.random.default_rng(42)


def random_graphs(n_graphs, max_nodes, n_features=N_FEATURES, min_nodes=3, extra_edges=2):
    """Padded batch of random section graphs: sequence edges, intro<->last, a few random
    extra edges, self-loops; padding rows/cols zero."""
    X = np.zeros((n_graphs, max_nodes, n_features), np.float32)
    A = np.zeros((n_graphs, max_nodes, max_nodes), np.float32)
    M = np.zeros((n_graphs, max_nodes), np.float32)
    for g in range(n_graphs):
        n = int(rng.integers(min_nodes, max_nodes + 1))
        X[g, :n] = rng.normal(size=(n, n_features))
        M[g, :n] = 1.0
        idx = np.arange(n)
        A[g, idx, idx] = 1.0
        A[g, idx[:-1], idx[1:]] = A[g, idx[1:], idx[:-1]] = 1.0
        A[g, 0, n - 1] = A[g, n - 1, 0] = 1.0
        for _ in range(extra_edges):
            i, j = rng.integers(0, n, size=2)
            A[g, i, j] = A[g, j, i] = 1.0
    return X, A, M


def pad_to(X, A, M, n_new):
    """Add zero padding nodes at the end."""
    b, n, f = X.shape
    X2 = np.zeros((b, n_new, f), np.float32); X2[:, :n] = X
    A2 = np.zeros((b, n_new, n_new), np.float32); A2[:, :n, :n] = A
    M2 = np.zeros((b, n_new), np.float32); M2[:, :n] = M
    return X2, A2, M2


def permute(X, A, M, perm):
    return X[:, perm], A[:, perm][:, :, perm], M[:, perm]


def predict(model, X, A, M):
    return np.asarray(model([X, A, M], training=False))


def check(name, cond, detail=""):
    assert cond, f"FAILED {name} {detail}"
    print(f"  ok  {name} {detail}")


print("Keras", keras.__version__, "| backend", keras.backend.backend(),
      "| GPUs:", tf.config.list_physical_devices("GPU"))

# (a) GraphConv on a 3-node path with self-loops, identity W, no bias == numpy D^-1/2 A D^-1/2 X
print("(a) GraphConv vs numpy on a 3-node path")
with tf.device(CPU):
    A_np = np.array([[1, 1, 0], [1, 1, 1], [0, 1, 1]], np.float32)
    X_np = np.arange(9, dtype=np.float32).reshape(3, 3) + 1.0
    d = A_np.sum(1)
    expected = np.diag(d ** -0.5) @ A_np @ np.diag(d ** -0.5) @ X_np
    gc = GraphConv(3, use_bias=False, kernel_initializer="identity")
    got = np.asarray(gc([X_np[None], A_np[None], np.ones((1, 3), np.float32)]))[0]
    check("matches numpy", np.allclose(got, expected, atol=1e-6),
          f"max |diff| {np.abs(got - expected).max():.2e}")
    # same graph with 2 padding nodes, mask passed and mask derived from degree
    Xp, Ap, Mp = pad_to(X_np[None], A_np[None], np.ones((1, 3), np.float32), 5)
    got3 = np.asarray(gc([Xp, Ap, Mp]))[0]
    got2 = np.asarray(gc([Xp, Ap]))[0]
    check("padding rows zero, real rows unchanged, no NaN",
          np.isfinite(got3).all() and np.allclose(got3[:3], expected, atol=1e-6)
          and np.all(got3[3:] == 0) and np.allclose(got2, got3))

with tf.device(CPU):
    keras.utils.set_random_seed(42)
    gcn = build_gcn(N_FEATURES, N_CLASSES)
    keras.utils.set_random_seed(42)
    gat = build_gat(N_FEATURES, N_CLASSES)
print(f"count_params: GCN {gcn.count_params():,} | GAT {gat.count_params():,}")

# (b) padding invariance
print("(b) padding invariance")
with tf.device(CPU):
    X, A, M = random_graphs(8, 10)
    Xp, Ap, Mp = pad_to(X, A, M, 15)
    for model in (gcn, gat):
        p1, p2 = predict(model, X, A, M), predict(model, Xp, Ap, Mp)
        diff = np.abs(p1 - p2).max()
        check(f"{model.name}: 10 -> 15 nodes", np.isfinite(p2).all() and diff < 1e-5, f"max |diff| {diff:.2e}")

# (c) permutation equivariance (GraphConv) and invariance (models)
print("(c) permutation equivariance / invariance")
with tf.device(CPU):
    X, A, M = random_graphs(8, 12)
    perm = rng.permutation(12)
    Xq, Aq, Mq = permute(X, A, M, perm)
    gc = GraphConv(16, activation="relu")
    h, hq = np.asarray(gc([X, A, M])), np.asarray(gc([Xq, Aq, Mq]))
    diff = np.abs(h[:, perm] - hq).max()
    check("GraphConv(P X, P A P^T) == P GraphConv(X, A)", diff < 1e-5, f"max |diff| {diff:.2e}")
    ga = GraphAttention(8, heads=2)
    h, hq = np.asarray(ga([X, A, M])), np.asarray(ga([Xq, Aq, Mq]))
    diff = np.abs(h[:, perm] - hq).max()
    check("GraphAttention equivariant", diff < 1e-5, f"max |diff| {diff:.2e}")
    for model in (gcn, gat):
        diff = np.abs(predict(model, X, A, M) - predict(model, Xq, Aq, Mq)).max()
        check(f"{model.name} output invariant", diff < 1e-5, f"max |diff| {diff:.2e}")

# (d) structure sensitivity: GCN sees A, a masked-mean MLP does not
print("(d) structure sensitivity")
with tf.device(CPU):
    X, _, M = random_graphs(8, 10, min_nodes=5)
    n_real = M.sum(1).astype(int)
    A_seq = np.zeros((8, 10, 10), np.float32)
    A_full = np.zeros((8, 10, 10), np.float32)
    for g, n in enumerate(n_real):
        idx = np.arange(n)
        A_seq[g, idx, idx] = 1.0
        A_seq[g, idx[:-1], idx[1:]] = A_seq[g, idx[1:], idx[:-1]] = 1.0
        A_full[g, :n, :n] = 1.0
    diff_gcn = np.abs(predict(gcn, X, A_seq, M) - predict(gcn, X, A_full, M)).max()
    check("GCN output changes with A", diff_gcn > 1e-4, f"max |diff| {diff_gcn:.2e}")
    # masked-mean MLP built from the same pieces (mean half of MaskedReadout -> Dense softmax)
    x_in = keras.Input((None, N_FEATURES), name="X"); a_in = keras.Input((None, None), name="A")
    m_in = keras.Input((None,), name="mask")
    pooled = MaskedReadout()([x_in, m_in])[:, :N_FEATURES]
    mlp = keras.Model([x_in, a_in, m_in], layers.Dense(N_CLASSES, activation="softmax")(
        layers.Dense(64, activation="relu")(pooled)))
    diff_mlp = np.abs(predict(mlp, X, A_seq, M) - predict(mlp, X, A_full, M)).max()
    check("masked-mean MLP unchanged", diff_mlp == 0.0, f"max |diff| {diff_mlp:.2e}")

# (e) attention rows sum to 1 over neighbours, 0 off-edge, 0 for padding rows
print("(e) attention coefficients")
with tf.device(CPU):
    X, A, M = random_graphs(8, 12)
    att = get_attention(gat, X, A, M)
    check("shape (batch, heads, n, n)", att.shape == (8, 4, 12, 12), str(att.shape))
    row_sum = att.sum(-1)                                   # (b, H, n)
    real = M[:, None, :].repeat(4, axis=1) > 0
    check("real rows sum to 1", np.allclose(row_sum[real], 1.0, atol=1e-5),
          f"max |sum-1| {np.abs(row_sum[real] - 1).max():.2e}")
    check("padding rows are 0", np.all(row_sum[~real] == 0))
    off_edge = np.broadcast_to((A == 0)[:, None], att.shape)
    check("off-edge entries are 0", np.all(att[off_edge] == 0))
    check("finite", np.isfinite(att).all())
    layer = gat.get_layer("gat_1")
    h_in = keras.Model(gat.inputs, layer.input)([X, A, M])
    _, att_eager = layer(h_in, return_attention=True, training=False)
    diff = np.abs(att - np.asarray(att_eager)).max()
    check("get_attention == eager call of gat_1", diff < 1e-6, f"max |diff| {diff:.2e}")
    # empty graph (all-zero mask) through the readout and both models
    Z = np.zeros((2, 6, N_FEATURES), np.float32)
    ZA = np.zeros((2, 6, 6), np.float32)
    ZM = np.zeros((2, 6), np.float32)
    r = np.asarray(MaskedReadout()([np.ones((2, 6, 3), np.float32), ZM]))
    check("readout of all-zero mask is 0", np.all(r == 0) and r.shape == (2, 6))
    check("models finite on empty graphs",
          np.isfinite(predict(gcn, Z, ZA, ZM)).all() and np.isfinite(predict(gat, Z, ZA, ZM)).all())


def fit_random(builder, device=None, epochs=5):
    X, A, M = random_graphs(96, 15)
    y = rng.integers(0, N_CLASSES, size=96)
    keras.utils.set_random_seed(42)
    model = builder(N_FEATURES, N_CLASSES)
    model.compile(optimizer=keras.optimizers.Adam(1e-3), loss="sparse_categorical_crossentropy",
                  metrics=["accuracy"])
    t0 = time.perf_counter()
    hist = model.fit([X, A, M], y, batch_size=32, epochs=epochs, validation_split=0.25, verbose=0)
    return model, hist.history, time.perf_counter() - t0


# (f) 5-epoch fit, batch 32, max_nodes 15, 398 features, default device
print("(f) 5-epoch fit on random data")
for builder in (build_gcn, build_gat):
    model, h, secs = fit_random(builder)
    check(f"{model.name}: losses finite", np.isfinite(h["loss"]).all() and np.isfinite(h["val_loss"]).all(),
          f"loss {h['loss'][0]:.4f} -> {h['loss'][-1]:.4f}, {secs:.1f} s")

# (g) .keras save/load round trip
print("(g) .keras save/load round trip")
os.makedirs(SAVE_DIR, exist_ok=True)
with tf.device(CPU):
    X, A, M = random_graphs(16, 14)
    for builder in (build_gcn, build_gat):
        model, _, _ = fit_random(builder, epochs=1)
        path = os.path.join(SAVE_DIR, f"{model.name}.keras")
        model.save(path)
        loaded = keras.models.load_model(path)
        p1, p2 = predict(model, X, A, M), predict(loaded, X, A, M)
        check(f"{model.name}: identical predictions after reload", np.array_equal(p1, p2),
              f"max |diff| {np.abs(p1 - p2).max():.2e}")
        if builder is build_gat:
            a1, a2 = get_attention(model, X, A, M), get_attention(loaded, X, A, M)
            check("gat: attention identical after reload", np.array_equal(a1, a2))

# (h) short fit on the GPU
print("(h) GPU fit")
gpus = tf.config.list_physical_devices("GPU")
assert gpus, "FAILED (h): no GPU visible to TensorFlow"
with tf.device("/GPU:0"):
    for builder in (build_gcn, build_gat):
        model, h, secs = fit_random(builder, epochs=3)
        on_gpu = "GPU" in model.get_layer("grade").kernel.value.device
        check(f"{model.name}: fit on GPU, losses finite", on_gpu and np.isfinite(h["loss"]).all(),
              f"device {model.get_layer('grade').kernel.value.device}, {secs:.1f} s (incl. JIT)")

# (i) GraphAttention vs an independent NumPy implementation of Velickovic et al. (2018)
def gat_reference(X, A, M, W, a_src, a_dst, bias, heads, units, concat, slope=0.2):
    """Eqs. 1-6 node by node with loops: z = h W_k, e_ij = LeakyReLU(a_k^T [z_i || z_j]) with
    a_k = [a_src_k || a_dst_k], softmax over j with A_ij > 0, h'_i = sum_j alpha_ij z_j; heads
    concatenated or averaged, then bias and ELU; padded nodes zero."""
    b, n, _ = X.shape
    out = np.zeros((b, n, heads * units if concat else units))
    for g in range(b):
        for i in range(n):
            if M[g, i] == 0:
                continue
            nbrs = [j for j in range(n) if A[g, i, j] > 0]
            per_head = []
            for k in range(heads):
                Wk = W[:, k * units:(k + 1) * units].astype(np.float64)
                z = X[g].astype(np.float64) @ Wk
                ak = np.concatenate([a_src[k], a_dst[k]])
                e = np.array([ak @ np.concatenate([z[i], z[j]]) for j in nbrs])
                e = np.where(e > 0, e, slope * e)
                alpha = np.exp(e - e.max()); alpha /= alpha.sum()
                per_head.append(sum(alpha[t] * z[j] for t, j in enumerate(nbrs)))
            h = np.concatenate(per_head) if concat else np.mean(per_head, axis=0)
            h = h + bias
            out[g, i] = np.where(h > 0, h, np.expm1(h))
    return out


print("(i) GraphAttention vs NumPy reference (Velickovic et al. Eqs. 1-6)")
with tf.device(CPU):
    X, A, M = pad_to(*random_graphs(4, 7, n_features=6), 9)
    for concat in (True, False):
        keras.utils.set_random_seed(7)
        ga = GraphAttention(5, heads=3, concat=concat, activation="elu")
        ga([X, A, M])                                           # build
        # explicit distinct values, so a swap of attn_src and attn_dst cannot go unnoticed
        for v in (ga.attn_src, ga.attn_dst, ga.bias):
            v.assign(rng.normal(size=v.shape).astype(np.float32))
        W, a_s, a_d = (np.asarray(v) for v in (ga.kernel, ga.attn_src, ga.attn_dst))
        bias = np.asarray(ga.bias)
        got = np.asarray(ga([X, A, M]))
        ref = gat_reference(X, A, M, W, a_s, a_d, bias, 3, 5, concat)
        diff = np.abs(got - ref).max()
        check(f"concat={concat}: layer == reference", diff < 1e-5, f"max |diff| {diff:.2e}")
        # the reference tells attn_src from attn_dst: with them swapped in the layer it must fail
        ga.attn_src.assign(a_d); ga.attn_dst.assign(a_s)
        diff_sw = np.abs(np.asarray(ga([X, A, M])) - ref).max()
        check(f"concat={concat}: swapped attn_src/attn_dst rejected", diff_sw > 1e-2,
              f"max |diff| {diff_sw:.2e}")

print(f"\nAll checks passed. count_params: GCN {gcn.count_params():,} | GAT {gat.count_params():,}")
