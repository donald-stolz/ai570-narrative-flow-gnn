# Ablation: does the GCN gain from the similarity edges? (The sequence edges already include intro <-> conclusion,
# so this isolates the similarity edges only.) To keep the CV column comparable, both arms use the same layer sizes
# (those of the best all-edges GCN) and the all-edges arm is averaged over its 3 thresholds instead of taking the
# best one, so neither arm is a best-of-several pick. The test columns are the refit models from 07.
gcn_units = cfg_label(best_cfg["GCN"]["hp"], ("sequence", None)).split(", ")[0]
cv_abl = [cv_df[(cv_df["model"] == n) & cv_df["config"].str.startswith(gcn_units + ", ")]
          .groupby("fold")["macro_f1"].mean()   # one value per fold, so both SDs are across folds
          for n in ["GCN (seq. edges)", "GCN"]]
abl = pd.DataFrame({
    f"CV macro-F1, units {gcn_units}": [v.mean() for v in cv_abl],
    "CV macro-F1 SD": [v.std() for v in cv_abl],
    "test accuracy": [test_results["GCN (seq. edges)"]["accuracy"], test_results["GCN"]["accuracy"]],
    "test macro-F1": [test_results["GCN (seq. edges)"]["macro_f1"], test_results["GCN"]["macro_f1"]],
    "test C/D recall": [test_results["GCN (seq. edges)"]["cd_recall"], test_results["GCN"]["cd_recall"]],
}, index=["sequence edges only", f"+ similarity edges (mean of {len(SIM_THRESHOLDS)} thresholds in CV)"]).T
print("Refit configurations: sequence", best_cfg["GCN (seq. edges)"]["config"], "| all edges", best_cfg["GCN"]["config"])
display(abl.round(3))
