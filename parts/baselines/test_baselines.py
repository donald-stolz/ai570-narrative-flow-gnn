"""Smoke tests for baselines.py on random tensors. Run: python -B test_baselines.py (CPU or GPU)."""
import os
import tempfile

import numpy as np
import keras
import tensorflow as tf

from baselines import fit_tfidf_lr, build_mlp, build_gru

SEED = 42
BATCH, MAX_NODES, N_FEATURES, N_CLASSES = 8, 12, 398, 4
SAVE_DIR = tempfile.mkdtemp(prefix="baselines_test_")
# cuDNN's GRU rejects a mask with no True entry, so the all-zero-mask case runs for the GRU on CPU
# only. Real graphs always have at least one node (the intro), so this never arises on real data.
ON_GPU = bool(tf.config.list_physical_devices("GPU"))


def random_graphs(rng, batch, max_nodes, n_features):
    """Random padded graphs: 3..max_nodes real nodes first, zero padding after, symmetric A with self-loops."""
    n_real = rng.integers(3, max_nodes + 1, size=batch)
    n_real[0], n_real[1] = 3, max_nodes                      # cover both ends of the range
    mask = (np.arange(max_nodes)[None, :] < n_real[:, None]).astype("float32")
    X = rng.normal(size=(batch, max_nodes, n_features)).astype("float32") * mask[:, :, None]
    upper = np.triu(rng.random((batch, max_nodes, max_nodes)) < 0.3, k=1)
    A = (upper | upper.transpose(0, 2, 1)).astype("float32")
    A[:, np.arange(max_nodes), np.arange(max_nodes)] = 1.0
    A *= mask[:, :, None] * mask[:, None, :]
    return X, A, mask


def pad_more(X, A, mask, extra):
    """Append `extra` zero-padded nodes."""
    X2 = np.pad(X, ((0, 0), (0, extra), (0, 0)))
    A2 = np.pad(A, ((0, 0), (0, extra), (0, extra)))
    m2 = np.pad(mask, ((0, 0), (0, extra)))
    return X2, A2, m2


def check_keras_model(name, builder, rng):
    keras.utils.set_random_seed(SEED)
    model = builder(N_FEATURES, N_CLASSES)
    assert [t.name for t in model.inputs] == ["X", "A", "mask"], model.inputs
    print(f"{name}: count_params() = {model.count_params():,}")

    X, A, mask = random_graphs(rng, BATCH, MAX_NODES, N_FEATURES)

    # Output shape and probabilities
    p = model.predict([X, A, mask], verbose=0)
    assert p.shape == (BATCH, N_CLASSES), p.shape
    assert np.all(np.isfinite(p))
    assert np.allclose(p.sum(axis=1), 1.0, atol=1e-5), p.sum(axis=1)

    # Padding invariance: extra zero-padded nodes change nothing
    p_pad = model.predict(list(pad_more(X, A, mask, 5)), verbose=0)
    diff = np.abs(p - p_pad).max()
    assert diff < 1e-5, f"{name} padding changed outputs by {diff}"

    # The mask is really used: noise in the padded rows of X changes nothing
    noise = rng.normal(size=X.shape).astype("float32") * (1.0 - mask)[:, :, None]
    p_noise = model.predict([X + noise, A, mask], verbose=0)
    assert np.abs(p - p_noise).max() < 1e-5, f"{name} reads padded nodes"

    # A is ignored: a different adjacency gives the same output
    p_a = model.predict([X, np.ones_like(A), mask], verbose=0)
    assert np.abs(p - p_a).max() < 1e-6

    # All-zero mask gives finite probabilities (no NaN)
    if name.startswith("gru") and ON_GPU:
        print(f"{name}: all-zero-mask case skipped on GPU (cuDNN needs at least one real node)")
    else:
        p_empty = model.predict([np.zeros_like(X), np.zeros_like(A), np.zeros_like(mask)], verbose=0)
        assert np.all(np.isfinite(p_empty)) and np.allclose(p_empty.sum(axis=1), 1.0, atol=1e-5)

    # 3-epoch fit on random data
    Xt, At, mt = random_graphs(rng, 32, MAX_NODES, N_FEATURES)
    yt = rng.integers(0, N_CLASSES, size=32)
    model.compile(optimizer="adam", loss="sparse_categorical_crossentropy", metrics=["accuracy"])
    hist = model.fit([Xt, At, mt], yt, epochs=3, batch_size=8, verbose=0)
    assert len(hist.history["loss"]) == 3 and np.all(np.isfinite(hist.history["loss"]))

    # .keras save/load round-trip
    os.makedirs(SAVE_DIR, exist_ok=True)
    path = os.path.join(SAVE_DIR, f"{name}.keras")
    model.save(path)
    loaded = keras.models.load_model(path)
    p_before = model.predict([X, A, mask], verbose=0)
    p_after = loaded.predict([X, A, mask], verbose=0)
    assert np.array_equal(p_before, p_after), np.abs(p_before - p_after).max()
    print(f"{name}: shape {p.shape}, padding diff {diff:.2e}, "
          f"fit losses {np.round(hist.history['loss'], 4).tolist()}, save/load identical")


def check_tfidf_lr(rng):
    topics = ["deploy a lambda function", "configure an s3 bucket", "set up a vpc with subnets",
              "train a sagemaker model", "write an iam policy", "launch an ec2 instance"]
    tails = ["then test it", "and check the console", "before cleaning up", "with the cli",
             "step by step"]
    texts = [f"{topics[i % len(topics)]} {tails[i % len(tails)]} in project {i}" for i in range(30)]
    y = np.arange(30) % N_CLASSES
    pipe = fit_tfidf_lr(texts, y)
    proba = pipe.predict_proba(texts)
    assert proba.shape == (30, N_CLASSES), proba.shape
    assert np.allclose(proba.sum(axis=1), 1.0)
    print(f"tfidf_lr: vocabulary {len(pipe.named_steps['tfidf'].vocabulary_)} terms "
          f"(min_df={pipe.named_steps['tfidf'].min_df}), predict_proba {proba.shape}")

    # Tiny data: no term appears twice, so min_df falls back to 1
    tiny = ["alpha beta", "gamma delta", "epsilon zeta", "eta theta"]
    pipe_tiny = fit_tfidf_lr(tiny, np.arange(4))
    assert pipe_tiny.named_steps["tfidf"].min_df == 1
    assert pipe_tiny.predict_proba(tiny).shape == (4, N_CLASSES)
    print("tfidf_lr: min_df fallback to 1 on 4 unique documents works")


if __name__ == "__main__":
    rng = np.random.default_rng(SEED)
    check_keras_model("mlp", build_mlp, rng)
    check_keras_model("gru", build_gru, rng)
    check_keras_model("gru_unidirectional", lambda f, c: build_gru(f, c, bidirectional=False), rng)
    check_tfidf_lr(rng)
    print("ALL BASELINE TESTS PASSED")
