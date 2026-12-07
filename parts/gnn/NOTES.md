# gnn piece: notes

Files: `gnn.py` (layers, builders, attention helper; imports only `keras`), `test_gnn.py` (checks a–i),
`test_planted_signal.py` (can the models learn section order?).
Check: `cd "/home/don/PSU/AI-570/Final Project/parts/gnn" && python -B test_gnn.py && python -B test_planted_signal.py`
in the course venv, both exit 0 on 2026-12-05.

Check (i) compares `GraphAttention` (3 heads, concat and mean, padded batch) with a loop-based NumPy
implementation of Veličković et al. Eqs. 1–6 (max |diff| < 1e-5) and fails with `attn_src` and
`attn_dst` swapped. The test assigns distinct values to `attn_src` and `attn_dst`. (They used to start identical,
because both came from one initializer instance; `gnn.py` now clones it for `attn_dst`.)
Training separates them through their gradients.

## Planted-signal check (`test_planted_signal.py`, about 80 s on CPU)

Originals (A, class 0) vs copies with their steps shuffled (`parts/data/corrupt.py`, D, class 1),
same group as their original, split with `metrics.holdout_split` (25 % of groups held out), 60
epochs, seeds 0–2. A shuffle keeps the bag of node features, so the mean-pool MLP gets identical
input for an original and its copy (checked: max |diff| 1e-6) and must sit at 0.5. Pass: GCN
(`edges="sequence"`) and BiGRU beat chance on every split (one-sided binomial p < 0.01) with a
mean of at least 0.80; MLP within 0.05 of 0.5.

| Route | GCN | BiGRU | MLP |
|---|---|---|---|
| Real text: 75 ordered step subsets (3–n steps) of the 3 fixtures, through `load_dataset` + MiniLM, 38 test graphs | 0.921 / 0.868 / 0.763 | 0.974 / 0.921 / 0.842 | 0.5 / 0.5 / 0.5 |
| Synthetic feature space: node t of n = (t/(n−1))·v + noise (sd 0.1), 16-d, 5–12 nodes, 60 test graphs | 0.900 / 0.883 / 0.900 | 0.983 / 0.967 / 1.0 | 0.5 / 0.5 / 0.5 |
| Real text, leave one fixture out (printed, not asserted) | 0.58 / 0.70 / 0.50 | 0.82 / 0.62 / 0.76 | 0.5 / 0.5 / 0.5 |

- Over seeds 0–5 (exploration run), real text gave GCN 0.763–0.947 and BiGRU 0.842–0.974; synthetic gave GCN 0.85–0.90 and BiGRU 0.97–1.0.
- The real-text subsets of one fixture share sections, so the held-out result shows the models learn which section follows which. It does not show order learning that transfers to unseen projects. Leave-one-fixture-out, with only 2 training projects, is weak for the GCN (mean 0.59) and better for the BiGRU (mean 0.73).
- The GCN learns order more weakly than the BiGRU on both routes. A first synthetic design in which order was only "neighbours are close" in a random walk left all three models at chance. A position code in one feature plus unit noise in 15 others left the GCN at about 0.59 and the BiGRU at about 0.75. With the noise removed, the BiGRU reached 1.0, and the GCN reached 0.95–1.0 with dropout 0 but 0.55–0.88 at the default dropout 0.3, because input dropout erases the single informative feature. That is why the asserted variant spreads the code over every feature.

## Paper passages implemented

Both papers were read from the arXiv PDFs on 2026-12-04. Page numbers are the PDF pages.

### Kipf & Welling (2017), arXiv:1609.02907v4, "Semi-Supervised Classification with Graph Convolutional Networks", ICLR 2017

- **Sec. 2, Eq. 2 (p. 2).** The layer-wise rule is H^(l+1) = σ(D̃^-1/2 Ã D̃^-1/2 H^(l) W^(l)). Here Ã = A + I_N is "the adjacency matrix of the undirected graph G with added self-connections" and D̃_ii = Σ_j Ã_ij.
- **Sec. 2.2, renormalisation trick and Eq. 8 (p. 3).** I_N + D^-1/2 A D^-1/2 → D̃^-1/2 Ã D̃^-1/2, and Z = D̃^-1/2 Ã D̃^-1/2 X Θ.
- **Sec. 3.1, Eq. 9 (p. 3).** The two-layer model is softmax(Â ReLU(Â X W0) W1). Our builder follows the same pattern of ReLU between graph convolutions.
- **Sec. 5.2 (p. 6–7).** The paper's settings are dropout 0.5, L2 5·10^-4 on the first layer, and Glorot initialisation.

`GraphConv` implements Eq. 8 plus an optional bias. INTERFACE.md says the `A` it receives already contains the self-loops (it is the paper's Ã), so the layer only normalises it. `D̃^-1/2` is set to 0 where the degree is 0, so padding rows give no 1/sqrt(0). The X·W product is computed before Â·(XW), which gives the same result with fewer operations.

### Veličković et al. (2018), arXiv:1710.10903v3, "Graph Attention Networks", ICLR 2018

- **Sec. 2.1, Eq. 1–2 (p. 3).** e_ij = a(W h_i, W h_j). Masked attention means "we only compute e_ij for nodes j ∈ N_i … these will be exactly the first-order neighbors of i (including i)". α_ij is the softmax over j ∈ N_i.
- **Sec. 2.1, Eq. 3 (p. 3).** α_ij = softmax_j(LeakyReLU(a^T [W h_i ‖ W h_j])), where LeakyReLU has "negative input slope α = 0.2".
- **Sec. 2.1, Eq. 4 (p. 4).** h'_i = σ(Σ_j α_ij W h_j).
- **Sec. 2.1, Eq. 5 (p. 4).** K heads are concatenated, which gives K·F' features.
- **Sec. 2.1, Eq. 6 (p. 4).** The heads are averaged instead, and σ is applied after the average.
- **Sec. 3.3 (p. 7).** The first layer uses an ELU. Dropout is applied "to both layers' inputs, as well as to the normalized attention coefficients". L2 is λ = 0.0005.

`GraphAttention` implements Eq. 3–6. The vector a ∈ R^2F' is stored as two halves, a_src and a_dst, so a^T[W h_i ‖ W h_j] = a_src·W h_i + a_dst·W h_j. This is the same function, computed for all pairs at once. N_i is {j : A_ij > 0}. Because A contains self-loops, i ∈ N_i, which matches "including i".

## Choices INTERFACE.md does not settle

1. **Mask input.** `GraphConv` and `GraphAttention` take `[X, A, mask]`. `[X, A]` also works: the mask is then derived as degree > 0, which holds because real nodes have self-loops. The argument is not named `mask`, because that name collides with Keras's own masking.
2. **Padding safety.** Non-edges get a finite fill of -1e9 before the exp, not -inf, so gradients stay free of NaN. An attention row with no neighbours, as for a padding node, comes out as all zeros instead of uniform. `MaskedReadout` returns zeros for an all-zero mask. Every layer multiplies its node outputs by the mask.
3. **`build_gcn` defaults.** These are the ones the brief gives: units (128, 64), dropout 0.3, L2 1e-4.
   - Layout: Dropout on X → GraphConv(128, ReLU) → Dropout → GraphConv(64, ReLU) → Dropout → MaskedReadout (mean ‖ max, 128) → Dense(n_classes, softmax).
   - L2 is applied to every kernel: the GraphConv kernels and the head.
   - The head is a single Dense softmax layer. With about 400 graphs, no hidden head layer was added.
   - `proj_units=None` turns the optional per-node Dense projection off by default, because the first GraphConv already maps 398 → 128 features. Passing a number adds a Dense(ReLU) projection before it.
4. **`build_gat` layout.**
   - GraphAttention(32, 4 heads, concat, ELU) → GraphAttention(32, 4 heads, averaged, ELU) → MaskedReadout (64) → Dense softmax.
   - ELU follows GAT Sec. 3.3. The GCN keeps ReLU, as the brief says.
   - The second layer averages its heads (Eq. 6 style). The paper reserves averaging for the final layer, and this is our last node-level layer, which keeps the readout small.
   - `dropout` is used both on the layer inputs and on the attention coefficients, as in Sec. 3.3. L2 is on the W kernels and the head, not on the attention vectors.
5. **Attention for the demo.**
   - `get_attention(gat_model, X, A, mask)` returns a numpy array of shape (batch, heads, n, n) from the first GraphAttention layer, `gat_1`. Row i holds node i's weights over its neighbours.
   - `attention_model(gat_model)` returns the same output as a Keras model. It runs on a weight-copied clone of the layer, because this Keras nightly (3.16.0.dev2026100304) checks every graph node against the layer's first call. That first call returned a single tensor, so a second call returning (output, attention) fails with "Output … is not connected to `inputs`".
   - Test (e) checks that the clone's attention equals an eager `layer(..., return_attention=True)` call within 1e-6.
6. **Numerical tolerance.**
   - Checks (a)–(e) and (g) run on the CPU. On the GPU, TensorFlow uses TF32 matmuls by default, which can move outputs by about 1e-3.
   - Save/load on the same device reproduces predictions exactly (test g: max |diff| 0).
   - If the notebook asserts that the reloaded model reproduces the test predictions, compare on one device, or use `np.allclose` with atol of about 1e-4.

## Parameter counts (n_features = 398, n_classes = 4, defaults)

- `build_gcn`: 59,844. That is 398·128+128 = 51,072, plus 128·64+64 = 8,256, plus the head 128·4+4 = 516.
- `build_gat`: 68,260.
  - `gat_1`: 398·128 + 2·4·32 + 128 = 51,328.
  - `gat_2`: 128·128 + 256 + 32 = 16,672.
  - Head: 64·4+4 = 260.
