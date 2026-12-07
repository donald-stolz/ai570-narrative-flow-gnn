best_baseline = max(["TF-IDF + LR", "MLP (mean-pool)", "BiGRU (sequence)"], key=lambda n: best_cfg[n]["macro_f1"])   # chosen on CV
best_gnn = max(["GCN", "GAT"], key=lambda n: best_cfg[n]["macro_f1"])   # chosen on CV, not on the test set
for name in [best_gnn, best_baseline]:
    plot_confusion(np.array(test_results[name]["confusion"]), f"{name}: test confusion matrix"); plt.show()
