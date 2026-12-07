# Secondary task: pass (A/B) vs. flag (C/D), with P(flag) = P(C) + P(D).
binary_results = {name: evaluate_binary(y[test_idx], p) for name, p in test_probs.items()}
display(pd.DataFrame({n: {k: r[k] for k in ["precision", "recall", "f1", "roc_auc"]}
                      for n, r in binary_results.items()}).T.astype(float).round(3))
plot_roc(binary_results); plt.show()
