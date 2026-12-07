# Test results broken out by label source and by author type. Grades are tied to where a project comes from
# (see the crosstabs in Data Preprocessing), so the within-group rows show what a model adds beyond that.
for col in ["label_source", "author_type"]:
    rows = []
    vals = meta[col].iloc[test_idx].values
    for v in pd.unique(vals):
        sel = np.where(vals == v)[0]
        for name, p in test_probs.items():
            r = evaluate(y[test_idx][sel], p[sel])
            rows.append({col.replace("_", " "): v, "model": name, "n": len(sel), **{m: r[m] for m in SHOW}})
    display(pd.DataFrame(rows).set_index([col.replace("_", " "), "model"]).astype(float).round(3).rename(columns=SHORT))
