### Model Evaluation

Every model is scored on the same held-out test set: exact accuracy, within-one-tier accuracy, macro-F1, quadratic weighted kappa (QWK, which counts a miss by two tiers as worse than a miss by one), per-grade recall, and C/D recall (the share of true C/D projects predicted as C or D). The test scores come from one split, so the test plot has no error bars; the spread over CV folds is in the CV table above. The best baseline shown in the confusion matrices is chosen on CV macro-F1, like the GNN.

The last row, "Author type only", is a reference and not a model: it predicts the most common training grade for the project's author type (NextWork team or community) without reading the project. A model has to beat it to show that it reads the content.
