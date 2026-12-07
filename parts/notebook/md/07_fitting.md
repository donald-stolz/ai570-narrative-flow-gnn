### Model Fitting and Validation

1. **Model 1 (TF-IDF + LR):** fit with scikit-learn on the training texts.
2. **Models 2–5 (MLP, GRU, GCN, GAT):** Keras models with the same three inputs (node features, adjacency, node mask), trained with Adam, balanced class weights, batch size 32 and early stopping (patience 15 on the loss of a separate stopping set, best weights restored). The 8 count features are standardised with statistics from the graphs each model is fitted on.
3. **Validation:** 5-fold stratified group cross-validation on the training split selects the similarity-edge threshold and the GCN/GAT sizes by mean macro-F1. Inside each fold, the Keras models train on 85% of the fold's training part and early-stop on the other 15% (a grouped split), and are scored on the untouched validation fold; TF-IDF + LR, which has no early stopping, trains on the whole training part. When a metric is undefined in a fold (a grade missing from it), its mean is over fewer folds, marked (k/5). Each model is then refit the same way on the whole training split (Keras: 85% fit, 15% stopping; TF-IDF + LR: 100%) and evaluated once on the test set.

The next two cells hold the baselines (`baselines.py`) and the graph layers (`gnn.py`); the evaluation helpers (`metrics.py`) were defined with the preprocessing code.
