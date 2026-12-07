# Baselines: choices INTERFACE.md does not settle

- **Layer names.** Custom layers are `BaselineMaskedMeanPool` and `BaselineBoolMask`, both registered
  under package `nfgnn`. The `Baseline` prefix keeps them from colliding with the gnn piece's
  layers when both modules are pasted into one notebook.
- **MLP.** Masked mean of X -> Dense(hidden, relu) -> Dropout -> Dense(n_classes, softmax). The mean
  divides by `max(real-node count, 1)`, so an all-zero mask gives zeros, not NaN.
- **GRU.** The float mask goes through `BaselineBoolMask` (`mask > 0.5`) and is passed to the RNN
  call as `mask=`. The GRU returns its last state (bidirectional: forward and backward states
  concatenated) -> Dropout -> Dense(n_classes, softmax). `dropout` here is a Dropout layer after
  the GRU, not the GRU's own input or recurrent dropout.
- **Seeding.** The builders do not seed themselves. Call `keras.utils.set_random_seed(42)` before
  each build, as the course convention says (the test does).
- **Keras warning (open decision).** Each time Keras traces the GRU model (build, fit,
  predict, load), it prints `UserWarning: Layer 'gru' ... does not support masking and will
  therefore destroy the mask information`. The warning is harmless: the GRU returns one vector, so
  there is no mask to pass downstream, and the test shows the mask is applied (noise in padded
  rows leaves the outputs unchanged). A filter inside `build_gru` does not help, because the
  warning comes back at predict and fit time. To hide it in the notebook, add
  `warnings.filterwarnings("ignore", message=".*does not support masking.*")` near the imports.
  I left that out because it would apply to the whole notebook.
- **TF-IDF min_df fallback.** `fit_tfidf_lr` first fits a vectorizer with `min_df=2`. If that
  raises `ValueError` (no term appears in two documents), it uses `min_df=1`.
- **TF-IDF column count.** `predict_proba` has one column per class seen in training
  (`pipeline.classes_`). If a training fold lacks a grade, it returns fewer than 4 columns. The
  stratified splits should prevent this, but the eval code should align columns via `classes_`
  if a fold can miss a class. Unlabeled rows (`y = -1`) must be filtered out before fitting.
- **CPU and GPU.** `python -B test_baselines.py` exits 0 both on the default GPU and with
  `CUDA_VISIBLE_DEVICES=""` (2026-12-05). On the GPU, Keras uses the cuDNN GRU kernel, which takes
  a mask only when all padding is at the end of each row (INTERFACE.md guarantees this) and
  rejects a row with no real node. The all-zero-mask case therefore runs for the GRU on CPU only;
  real graphs always have at least the intro node.
- **Planted order signal.** `parts/gnn/test_planted_signal.py` trains `build_gru` and `build_mlp`
  next to the GCN on originals vs step-shuffled copies. The BiGRU learns the order; the mean-pool
  MLP sits at exactly 0.5, since a shuffle does not change its pooled input. See `parts/gnn/NOTES.md`.

Parameter counts (n_features 398, n_classes 4, defaults): MLP 51,588; bidirectional GRU (64 units)
178,692; one-direction GRU 89,348.
