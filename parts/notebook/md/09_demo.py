DEMO_JSON = None   # path to any NextWork project content JSON; None = a test-set project
DEMO_INDEX = 0     # which test-set project to show when DEMO_JSON is None (pick one with a public page)

model = keras.models.load_model("narrative_flow_gnn.keras")
cfg = json.loads(Path("narrative_flow_gnn_config.json").read_text(encoding="utf-8"))
if DEMO_JSON:  # a fresh id, so it can never match another project's cached embeddings
    rec = {"id": f"demo-{uuid.uuid4().hex}", "title": Path(DEMO_JSON).stem, "author_type": "unknown",
           "project": json.loads(Path(DEMO_JSON).read_text(encoding="utf-8")), "label": None}
else:
    rec = raw[int(test_idx[DEMO_INDEX])]
# Work in a new temporary folder: no file from an earlier demo is visible, and the dataset's embeddings.npz is
# only read (copied in), never written. A test-set project reuses its cached embedding; a new one is encoded.
with tempfile.TemporaryDirectory() as tmp:
    tmp = Path(tmp)
    (tmp / "demo_project.jsonl").write_text(json.dumps(rec) + "\n", encoding="utf-8")
    shutil.copy(EMB_PATH, tmp / "embeddings.npz")
    Xd, Ad, md, yd, _, metad = load_dataset(tmp / "demo_project.jsonl", tmp / "embeddings.npz",
                                            edges=cfg["edges"], sim_threshold=cfg["sim_threshold"] or 0.7,
                                            dup_threshold=None)
Xd = scale_counts(Xd, md, {k: np.array(v, np.float32) for k, v in cfg["count_scaler"].items()})
prob = model.predict([Xd, Ad, md], verbose=0)[0]

print(f"Project: {rec.get('title')}")
print(f"Predicted grade: {GRADES[int(prob.argmax())]}   (true label: {metad['grade'].iloc[0]})")
for g, p in zip(GRADES, prob):
    print(f"  P({g}) = {p:.3f}  " + "#" * int(round(p * 40)))
n_real = int(md[0].sum())
k = int(prob.argmax())
if cfg["model"] == "GAT":  # attention each section receives, averaged over heads and senders
    att = get_attention(model, Xd, Ad, md)[0].mean(0)
    weights = att.sum(0)[:n_real]
else:  # leave-one-section-out: how much P(predicted grade) drops when that section is removed
    weights = np.zeros(n_real, np.float32)
    for i in range(n_real):
        keep = [j for j in range(n_real) if j != i]
        # Rebuild the graph without section i: positions renumbered, neighbours rejoined, same edge rules
        X1, A1, m1 = np.zeros_like(Xd), np.zeros_like(Ad), np.zeros_like(md)
        Xk = Xd[0, keep].copy()
        Xk[:, EMB_DIM] = np.arange(len(keep)) / max(len(keep) - 1, 1)
        types = [SECTION_TYPES[t] for t in Xk[:, EMB_DIM + 1: EMB_DIM + 1 + len(SECTION_TYPES)].argmax(1)]
        X1[0, : n_real - 1] = Xk
        A1[0, : n_real - 1, : n_real - 1] = build_adjacency(Xk[:, :EMB_DIM], types, edges=cfg["edges"],
                                                            sim_threshold=cfg["sim_threshold"] or 0.7)
        m1[0, : n_real - 1] = 1
        weights[i] = prob[k] - model.predict([X1, A1, m1], verbose=0)[0][k]
    print("Leave-one-section-out: drop in P(" + GRADES[k] + ") when each section is removed")
    for name, w in zip(metad["section_names"].iloc[0], weights):
        print(f"  {w:+.3f}  {name}")
fig = draw_project_graph(metad["section_names"].iloc[0], Ad[0], md[0], node_weights=weights,
                         title=f"{rec.get('title')}: predicted {GRADES[int(prob.argmax())]}")
plt.show()
