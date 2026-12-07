# Hold out 20% of the labeled projects once: stratified by grade, grouped so a project and its altered copies stay together.
y_lab, g_lab = y[labeled], groups[labeled]
tr_rel, te_rel = holdout_split(y_lab, g_lab, test_size=0.2, seed=SEED)
train_idx, test_idx = labeled[tr_rel], labeled[te_rel]
assert not set(groups[train_idx]) & set(groups[test_idx]), "a group spans train and test"
split_table = pd.DataFrame({
    "train": pd.Series(y[train_idx]).map(dict(enumerate(GRADES))).value_counts(),
    "test": pd.Series(y[test_idx]).map(dict(enumerate(GRADES))).value_counts(),
}).reindex(GRADES).fillna(0).astype(int)
split_table.loc["total"] = split_table.sum()
display(split_table)
folds = cv_folds(y[train_idx], groups[train_idx], n_splits=5, seed=SEED)
print("CV fold sizes (train / val):", [(len(a), len(b)) for a, b in folds])
