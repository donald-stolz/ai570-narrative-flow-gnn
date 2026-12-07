t0 = time.time()
X, A, mask, y, groups, meta = load_dataset(DATA_PATH, EMB_PATH, edges="all", sim_threshold=0.7,
                                          dup_threshold=DUP_THRESHOLD)
N_FEATURES = X.shape[-1]
print(f"Loaded {len(y)} projects in {time.time() - t0:.1f} s")
print("X", X.shape, "| A", A.shape, "| mask", mask.shape)

# Checks: every project has >= 3 nodes, and the label counts match projects.jsonl.
raw = read_jsonl(DATA_PATH)
assert len(raw) == len(y)
assert (meta["n_nodes"] >= 3).all()
file_counts = Counter(r["label"]["grade"] for r in raw if r.get("label"))
loaded_counts = Counter(meta["grade"].dropna())
assert file_counts == loaded_counts, (file_counts, loaded_counts)
assert np.allclose(mask.sum(1), meta["n_nodes"])
labeled = np.where(y >= 0)[0]
print(f"Labeled: {len(labeled)} | unlabeled: {len(y) - len(labeled)}")
print("Grade counts:", {g: loaded_counts.get(g, 0) for g in GRADES})

# Duplicate control: records that share a group, a URL or a normalised title, or whose mean section embeddings
# have cosine >= DUP_THRESHOLD, are put in one group, so near-copies never sit on both sides of a split.
n_before = len({str(r.get("group") or r["id"]) for r in raw})
print(f"Split groups: {n_before} before duplicate control, {len(set(groups))} after "
      f"({n_before - len(set(groups))} merged; cosine rule {'off' if DUP_THRESHOLD is None else f'>= {DUP_THRESHOLD}'})")
dup_pairs = near_duplicate_pairs(meta, X, mask, threshold=0.95)
print(f"Pairs with mean-embedding cosine >= 0.95 (shown for review): {len(dup_pairs)}")
display(dup_pairs.head(10))
