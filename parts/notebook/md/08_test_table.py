test_results = {name: evaluate(y[test_idx], p) for name, p in test_probs.items()}
test_df = pd.DataFrame(test_results).T[METRICS].astype(float)
display(test_df[METRICS].round(3).rename(columns=SHORT))
recall_df = pd.DataFrame({n: r["recall_per_class"] for n, r in test_results.items()}).T.astype(float).round(3)
print("Test recall per grade (NaN = no test projects of that grade):")
display(recall_df)
fig = plot_model_comparison(test_df, title=f"Test-set scores (one held-out split of {len(test_idx)} projects; no error bars)"); plt.show()
