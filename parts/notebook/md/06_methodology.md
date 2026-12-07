### Methodology

1. **Deep learning process.** Content JSON → section graph (preprocessing above) → five models and one ablation variant (a GCN with sequence edges only) trained on the same split → held-out test evaluation. A stratified 20% test set is held out once, grouped so that a project and any near-duplicate of it or other project by the same community author (see duplicate control above) never sit on both sides. The other 80% is used for 5-fold stratified group cross-validation, which selects the similarity threshold and the GNN's hyperparameters. Each model is then refit and scored once on the test set: TF-IDF + LR on the full 80%, the Keras models on 85% of it with the other 15% (grouped) used only for early stopping. Every Keras model uses Adam, sparse categorical cross-entropy, balanced class weights (the grades are imbalanced) and early stopping on the loss of a grouped 15% stopping set that is never scored, with `keras.utils.set_random_seed(42)` before each build.

2. **Models.**

 * **Model 1: TF-IDF + logistic regression**
    * The non-deep floor. Word and bigram TF-IDF over the whole project text, then a class-balanced logistic regression. It sees vocabulary, not structure.

 * **Model 2: Mean-pooled MLP**
    * Averages the node feature vectors over the real nodes and classifies the average with a dense layer. It sees the same features as the GNN, but neither order nor edges.

 * **Model 3: Bidirectional GRU**
    * Reads the sections in order with a gated recurrent unit (the recurrent cell from Assignment 3) in both directions. It sees order, but not the intro ↔ conclusion link or the similarity edges.

 * **Model 4: Graph convolutional network (GCN)**
    * Each layer replaces a node's representation with a degree-normalised average of its neighbours' representations, transformed by a learned weight matrix: H' = σ(D^-1/2 Â D^-1/2 H W), where Â is the adjacency with self-loops and D its degree matrix (Kipf & Welling, 2017). Two layers let information travel two hops along the edges. A masked mean-and-max readout turns the node vectors into one project vector, and a dense softmax layer outputs P(A), P(B), P(C), P(D). The `GraphConv` layer is written here in Keras.

 * **Model 5: Graph attention network (GAT)**
    * Like the GCN, but each node learns how much weight to give each neighbour, through attention coefficients normalised with a softmax over the node's neighbours, with several heads (Veličković et al., 2018). Two attention layers are used (four heads concatenated, then averaged), with the same readout and output layer as the GCN. The attention weights show which section links the model relied on, and the demo draws them.

 * **Ablation:** the GCN with sequence edges only (no similarity edges), to measure what the similarity edges add (both variants keep the intro ↔ mission-accomplished edge, so only the similarity edges are tested).

 * **Ensemble method:** none. With a few hundred projects, the comparison between single models is the result.

3. **Keywords:** graph convolutional network, graph attention network, gated recurrent unit, sentence embeddings, transfer learning, cross-validation, class weights, multi-class classification, natural language processing
