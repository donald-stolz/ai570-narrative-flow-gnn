print("Grade by label source:")
display(pd.crosstab(meta["grade"].fillna("unlabeled"), meta["label_source"].fillna("none"), margins=True))
print("Grade by author type:")
display(pd.crosstab(meta["grade"].fillna("unlabeled"), meta["author_type"], margins=True))
display(meta[["n_nodes", "n_words"]].describe().round(1).T)

# Cosine similarity of non-adjacent section pairs (embeddings are L2-normalised, so the dot product is the cosine).
A_SEQ = load_dataset(DATA_PATH, EMB_PATH, edges="sequence", dup_threshold=DUP_THRESHOLD)[1]
sims = []
for i in range(len(y)):
    n = int(mask[i].sum())
    E = X[i, :n, :384]
    S = E @ E.T
    iu = np.triu_indices(n, k=1)
    keep = A_SEQ[i, :n, :n][iu] == 0          # pairs not already joined by a sequence or intro-conclusion edge
    sims.append(S[iu][keep])
sims = np.concatenate(sims)
print(f"Non-adjacent pairs: {len(sims)} | cosine min {sims.min():.2f}, median {np.median(sims):.2f}, "
      f"90th pct {np.percentile(sims, 90):.2f}, max {sims.max():.2f}")
print("Share of pairs at or above each threshold:", {t: f"{(sims >= t).mean():.1%}" for t in SIM_THRESHOLDS})

fig, axes = plt.subplots(1, 2, figsize=(10, 3.6))
axes[0].hist(meta["n_nodes"], bins=range(int(meta["n_nodes"].min()), int(meta["n_nodes"].max()) + 2), color="#4C72B0")
axes[0].set(title="Sections (nodes) per project", xlabel="nodes", ylabel="projects")
axes[1].hist(sims, bins=40, color="#4C72B0")
for t in SIM_THRESHOLDS:
    axes[1].axvline(t, color="#C44E52", ls="--", lw=1)
axes[1].set(title="Cosine similarity, non-adjacent sections", xlabel="cosine similarity", ylabel="pairs")
fig.tight_layout(); plt.show()

ex = int(labeled[0])
fig = draw_project_graph(meta["section_names"].iloc[ex], A[ex], mask[ex],
                         title=f"{meta['title'].iloc[ex]} (grade {meta['grade'].iloc[ex]})")
plt.show()
