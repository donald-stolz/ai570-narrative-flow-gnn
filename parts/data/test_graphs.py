"""Tests for graphs.py (plain asserts). Run after make_smoke.py:  python test_graphs.py

The cache-hit tests run first and check that sentence_transformers was never imported; the
cache-miss test at the end imports it on purpose.
"""

import json
import os
import shutil
import sys
import tempfile

import numpy as np

import graphs

HERE = os.path.dirname(os.path.abspath(__file__))
FIXTURES = os.path.join(HERE, "..", "fixtures")
SMOKE = os.path.join(HERE, "smoke_projects.jsonl")
SMOKE_NPZ = os.path.join(HERE, "smoke_embeddings.npz")
TMP = tempfile.mkdtemp(prefix="graphs_test_")


def fixture_projects():
    out = {}
    for name in sorted(os.listdir(FIXTURES)):
        path = os.path.join(FIXTURES, name, "project.json")
        if os.path.isfile(path):
            with open(path, encoding="utf-8") as f:
                out[name] = json.load(f)
    assert len(out) == 3
    return out


def test_parse_fixtures():
    for name, p in fixture_projects().items():
        secs = graphs.parse_project(p)
        tail = sum(1 for k in ("secretMission", "missionAccomplished", "beforeYouGo") if p.get(k))
        assert tail in (2, 3)
        assert len(secs) == 1 + len(p["steps"]) + tail, (name, len(secs))
        assert all(s["text"].strip() and s["word_count"] > 0 for s in secs), name
        types = [s["section_type"] for s in secs]
        assert types[0] == "intro" and types[-tail:] == ["secretMission", "missionAccomplished",
                                                         "beforeYouGo"][:tail], (name, types)
        assert secs[1]["name"] == f"Step 1: {p['steps'][0]['title'].strip()}"
        assert all(set(s["block_counts"]) for s in secs)
        print(f"  parse {name}: {len(secs)} nodes, words {[s['word_count'] for s in secs]}")


def test_parse_edge_cases():
    p = {"intro": {"blocks": [{"type": "paragraph", "content": [{"text": "Hi "}, {"text": "there",
                                                                  "marks": [{"type": "bold"}]}]}]},
         "steps": [{"title": "Go", "blocks": [{"type": "step", "title": "Go", "blocks": [
             {"type": "tabGroup", "tabs": [{"label": "macOS", "blocks": [
                 {"type": "code", "code": "brew install x"}]}]},
             {"type": "list", "items": [{"content": [{"text": "item one"}],
                                         "blocks": [{"type": "image", "alt": "nested alt"}]}]},
             {"type": "validationBox", "blocks": [{"type": "validation", "title": "Check it"}]},
             {"type": "callout", "title": "Tip", "blocks": [{"type": "quiz", "id": "q"}]}]}]}],
         "secretMission": {"blocks": []},
         "missionAccomplished": {"blocks": [{"type": "heading", "content": [{"text": "Done"}]}]},
         "beforeYouGo": {"blocks": [{"type": "image", "alt": ""}]}}
    secs = graphs.parse_project(p)
    assert [s["name"] for s in secs] == ["Intro", "Step 1: Go", "Mission accomplished"]  # empties skipped
    assert secs[0]["text"] == "Hi there"
    step = secs[1]
    for frag in ("Go", "macOS", "brew install x", "item one", "nested alt", "Check it", "Tip"):
        assert frag in step["text"], frag
    assert step["text"].count("Go\n") == 1          # step title not duplicated
    bc = step["block_counts"]
    assert bc["code"] == 1 and bc["image"] == 1 and bc["validation"] == 1 and bc["quiz"] == 1
    assert bc["callout"] == 1 and bc["tabGroup"] == 1 and bc["list"] == 1 and bc["step"] == 1


def test_cache_hit_no_import():
    assert "sentence_transformers" not in sys.modules
    recs = graphs.read_jsonl(SMOKE)
    embs = graphs.embed_sections(recs, SMOKE_NPZ)
    assert graphs.EMBED_STATS["encoded"] == 0 and graphs.EMBED_STATS["cached"] == len(recs)
    for r in recs:
        e = embs[r["id"]]
        assert e.dtype == np.float32 and e.shape == (len(graphs.parse_project(r["project"])), 384)
        assert np.allclose(np.linalg.norm(e, axis=1), 1.0, atol=1e-5)
    assert "sentence_transformers" not in sys.modules, "cache hit imported sentence_transformers"


def check_tensors(X, A, mask, y, groups, meta):
    n, m = mask.shape
    assert X.shape == (n, m, graphs.N_FEATURES) == (n, m, 398) and X.dtype == np.float32
    assert A.shape == (n, m, m) and A.dtype == np.float32 and mask.dtype == np.float32
    assert y.dtype == np.int64 and y.shape == (n,) and groups.shape == (n,)
    assert np.array_equal(mask.sum(1), meta["n_nodes"].to_numpy().astype(np.float32))
    assert np.array_equal(A, np.transpose(A, (0, 2, 1)))
    assert set(np.unique(A)) <= {0.0, 1.0}
    for g in range(n):
        k = int(meta["n_nodes"].iloc[g])
        assert np.all(mask[g, :k] == 1) and np.all(mask[g, k:] == 0)
        assert np.all(np.diag(A[g])[:k] == 1) and np.all(np.diag(A[g])[k:] == 0)
        assert not A[g, k:, :].any() and not A[g, :, k:].any() and not X[g, k:].any()
        for i in range(k - 1):
            assert A[g, i, i + 1] == 1
        pos = X[g, :k, 384]
        assert np.isclose(pos[0], 0) and np.isclose(pos[-1], 1)
        assert np.all(X[g, :k, 385:390].sum(1) == 1)
        assert len(meta["section_names"].iloc[g]) == k


def test_load_dataset_smoke():
    X, A, mask, y, groups, meta = graphs.load_dataset(SMOKE, SMOKE_NPZ, dup_threshold=None)
    check_tensors(X, A, mask, y, groups, meta)
    recs = graphs.read_jsonl(SMOKE)
    assert len(y) == len(recs) == 60
    assert [graphs.GRADES[v] for v in y] == [r["label"]["grade"] for r in recs]
    assert list(meta["grade"]) == [r["label"]["grade"] for r in recs]
    assert set(meta["label_source"]) == {"smoke-random"}
    assert list(groups) == [r["id"] for r in recs]                  # no group field -> id
    assert list(meta.columns) == ["id", "title", "group", "author_type", "label_source", "grade",
                                  "n_nodes", "n_words", "text", "section_names", "url"]
    assert meta["section_names"].iloc[0][0] == "Intro"
    # intro <-> missionAccomplished edge
    for g in range(len(y)):
        names = meta["section_names"].iloc[g]
        assert A[g, names.index("Intro"), names.index("Mission accomplished")] == 1
    # sequence edges only: no similarity edges
    Xs, As, ms, *_ , meta_s = graphs.load_dataset(SMOKE, SMOKE_NPZ, edges="sequence", dup_threshold=None)
    for g in range(len(y)):
        k = int(meta_s["n_nodes"].iloc[g])
        assert int(As[g].sum()) == k + 2 * (k - 1) + 2      # self-loops + chain + intro/MA pair
    assert (A >= As).all() and np.array_equal(X, Xs)
    # explicit max_nodes pads further; too small raises
    Xp, Ap, mp, *_ = graphs.load_dataset(SMOKE, SMOKE_NPZ, max_nodes=mask.shape[1] + 3,
                                      dup_threshold=None)
    assert Xp.shape[1] == mask.shape[1] + 3 and np.array_equal(Ap[:, :mask.shape[1], :mask.shape[1]], A)
    try:
        graphs.load_dataset(SMOKE, SMOKE_NPZ, max_nodes=3)
        raise AssertionError("max_nodes too small did not raise")
    except ValueError:
        pass
    assert "sentence_transformers" not in sys.modules
    return X, A, mask, y, groups, meta, As


def test_labels_groups_unlabeled():
    recs = graphs.read_jsonl(SMOKE)[:6]
    assert all("group" not in r for r in recs)
    recs[4]["group"] = None                                         # null -> id
    recs[5]["group"] = "source-project-1"                           # explicit group kept
    recs[0]["label"] = None
    recs[1]["label"] = {"grade": "D", "source": "graded", "evidence": "x"}
    recs[2]["label"] = {"grade": "A", "source": "graded", "evidence": "x"}
    path = os.path.join(TMP, "mini.jsonl")
    with open(path, "w", encoding="utf-8") as f:
        f.writelines(json.dumps(r) + "\n" for r in recs)
    X, A, mask, y, groups, meta = graphs.load_dataset(path, SMOKE_NPZ, dup_threshold=None)
    assert y[0] == -1 and meta["grade"].iloc[0] is None and meta["label_source"].iloc[0] is None
    assert y[1] == 3 and y[2] == 0
    assert list(groups) == [r["id"] for r in recs[:5]] + ["source-project-1"]   # group defaults to id
    assert list(meta["group"]) == list(groups)
    recs[3]["label"] = {"grade": "E", "source": "x", "evidence": ""}
    with open(path, "w", encoding="utf-8") as f:
        f.writelines(json.dumps(r) + "\n" for r in recs)
    try:
        graphs.load_dataset(path, SMOKE_NPZ)
        raise AssertionError("bad grade did not raise")
    except ValueError:
        pass


def test_too_few_nodes():
    bad = {"id": "tiny", "project": {"intro": {"blocks": [{"type": "paragraph", "content": [{"text": "x"}]}]},
                                     "steps": [], "missionAccomplished": {"blocks": []}}, "label": None}
    path = os.path.join(TMP, "tiny.jsonl")
    with open(path, "w", encoding="utf-8") as f:
        f.write(json.dumps(bad) + "\n")
    try:
        graphs.load_dataset(path, os.path.join(TMP, "tiny.npz"))
        raise AssertionError("1-node project did not raise")
    except ValueError as e:
        assert "tiny" in str(e)


def test_adjacency_unit():
    rng = np.random.default_rng(0)
    emb = graphs._l2(rng.normal(size=(6, 384)))
    emb[5] = emb[1]                                     # nodes 1 and 5 identical -> similarity 1
    types = ["intro", "step", "step", "step", "secretMission", "missionAccomplished"]
    seq = graphs.build_adjacency(emb, types, edges="sequence")
    full = graphs.build_adjacency(emb, types, edges="all", sim_threshold=0.5)
    assert seq[0, 5] == 1 and seq[1, 5] == 0 and full[1, 5] == 1 and full[5, 1] == 1
    assert int(full.sum() - seq.sum()) == 2
    S = graphs.similarity_matrix(emb)
    assert np.allclose(np.diag(S), 1, atol=1e-5) and np.allclose(S, S.T)


def test_cache_miss_partial():
    """Only missing ids are encoded; re-encoded rows match the cached ones. Imports the encoder."""
    recs = graphs.read_jsonl(SMOKE)[:4]
    cache = os.path.join(TMP, "partial.npz")
    with np.load(SMOKE_NPZ) as z:
        keep = [k for r in recs[1:] for k in (r["id"], graphs.HASH_PREFIX + r["id"])]
        np.savez(cache, **{k: z[k] for k in keep})                   # drop recs[0]
    embs = graphs.embed_sections(recs, cache)
    assert graphs.EMBED_STATS["encoded"] == 1 and graphs.EMBED_STATS["cached"] == 3
    with np.load(SMOKE_NPZ) as z:
        assert np.allclose(embs[recs[0]["id"]], z[recs[0]["id"]], atol=1e-5)
    with np.load(cache) as z:
        assert set(z.files) == {k for r in recs for k in (r["id"], graphs.HASH_PREFIX + r["id"])}
    graphs.embed_sections(recs, cache)
    assert graphs.EMBED_STATS["encoded"] == 0


def test_chunk_text():
    """Chunks fit the encoder and keep every word piece. Imports the encoder."""
    from sentence_transformers import SentenceTransformer
    tok = SentenceTransformer(graphs.MODEL_NAME, device="cpu").tokenizer
    count = lambda s: len(tok(s, add_special_tokens=False, truncation=False, verbose=False)["input_ids"])
    longest = max((s for p in fixture_projects().values() for s in graphs.parse_project(p)),
                  key=lambda s: s["word_count"])
    for text in (longest["text"], "short text", "x" * 5000 + " tail words", "word " * 600):
        pieces = graphs.chunk_text(text, tok)
        lengths = [count(p) for p in pieces]
        assert max(lengths) <= graphs.CHUNK_TOKENS, (max(lengths), len(text))
        if " " in text[:2000]:                          # cuts on word starts lose no word pieces
            assert sum(lengths) == count(text), (sum(lengths), count(text))
    assert graphs.chunk_text("short text", tok) == ["short text"]


def write_jsonl(name, recs):
    path = os.path.join(TMP, name)
    with open(path, "w", encoding="utf-8") as f:
        f.writelines(json.dumps(r) + "\n" for r in recs)
    return path


def test_count_scaler():
    """Statistics come from masked nodes of the fitting graphs only; padding stays zero."""
    X, _, mask, *_ = graphs.load_dataset(SMOKE, SMOKE_NPZ, dup_threshold=None)
    idx = np.arange(0, 40)
    sc = graphs.fit_count_scaler(X, mask, idx)
    real = X[idx][mask[idx] == 1][:, 390:398]
    assert sc["mean"].shape == sc["std"].shape == (8,) and sc["mean"].dtype == np.float32
    assert np.allclose(sc["mean"], real.mean(0), atol=1e-5)        # padding rows would pull it to 0
    assert not np.allclose(sc["mean"], X[idx][:, :, 390:398].reshape(-1, 8).mean(0), atol=1e-3)
    other = graphs.fit_count_scaler(X, mask, np.arange(40, 60))
    assert not np.allclose(sc["mean"], other["mean"])              # uses only graphs idx
    X0 = X.copy()
    Xs = graphs.scale_counts(X, mask, sc)
    assert np.array_equal(X, X0) and Xs.shape == X.shape and Xs.dtype == np.float32
    assert not Xs[mask == 0].any()                                  # padding still all zero
    assert np.array_equal(Xs[..., :390], X[..., :390])              # only count columns change
    z = Xs[idx][mask[idx] == 1][:, 390:398]
    assert np.allclose(z.mean(0), 0, atol=1e-4)
    assert np.allclose(z.std(0)[sc["std"] != 1], 1, atol=1e-3)
    const = X.copy()
    const[..., 390] = 2.0 * mask                                    # constant column: std 0 -> 1
    assert graphs.fit_count_scaler(const, mask, idx)["std"][0] == 1.0
    lists = {k: v.tolist() for k, v in sc.items()}                  # as stored in the JSON config
    assert np.allclose(graphs.scale_counts(X, mask, lists), Xs)


def test_duplicate_ids_raise():
    recs = graphs.read_jsonl(SMOKE)[:3]
    recs[2]["id"] = recs[0]["id"]
    try:
        graphs.load_dataset(write_jsonl("dupid.jsonl", recs), SMOKE_NPZ, dup_threshold=None)
        raise AssertionError("repeated id did not raise")
    except ValueError as e:
        assert recs[0]["id"] in str(e)


def test_duplicate_groups():
    """Same url, same normalised title and high cosine merge transitively; distinct projects stay apart."""
    recs = graphs.read_jsonl(SMOKE)
    a = [r for i, r in enumerate(recs) if i % 3 == 0][:4]          # fixture 0: near-duplicate texts
    b = [r for i, r in enumerate(recs) if i % 3 == 1][:2]          # fixture 1
    c = [r for i, r in enumerate(recs) if i % 3 == 2][:2]          # fixture 2
    b[0]["url"] = b[1]["url"] = "https://example.org/p/x/"
    b[1]["url"] = "https://example.org/p/x"                         # trailing slash normalised
    c[0]["title"], c[1]["title"] = "Launch a Cluster!", "launch  a cluster"
    c[1]["group"] = "zz-src"
    path = write_jsonl("dups.jsonl", a + b + c)              # smoke ids: cache hits, no encoding
    *_, groups, meta = graphs.load_dataset(path, SMOKE_NPZ)
    assert list(groups[:4]) == ["smoke-000"] * 4, groups                   # cosine >= 0.95, transitive
    assert list(groups[4:6]) == ["smoke-001"] * 2, groups                  # same url
    assert list(groups[6:8]) == ["smoke-002"] * 2, groups                  # same title; first name wins
    assert len(set(groups)) == 3 and list(meta["group"]) == list(groups)
    X, _, mask, *_, m2 = graphs.load_dataset(path, SMOKE_NPZ)
    pairs = graphs.near_duplicate_pairs(m2, X, mask)
    assert list(pairs.columns) == ["id_a", "id_b", "cosine", "same_title", "same_url"]
    assert pairs[pairs.same_url].shape[0] == 1 and pairs[pairs.same_title].shape[0] == 1
    *_, g_off, _ = graphs.load_dataset(path, SMOKE_NPZ, dup_threshold=None)
    assert list(g_off[:4]) == [r["id"] for r in a]              # cosine rule off; url/title still on
    assert list(g_off[4:]) == ["smoke-001"] * 2 + ["smoke-002"] * 2


def test_cache_stale_text():
    """A cached id whose text changed but whose section count did not is re-encoded. Imports the encoder."""
    recs = graphs.read_jsonl(SMOKE)[:2]
    cache = os.path.join(TMP, "stale.npz")
    with np.load(SMOKE_NPZ) as z:
        np.savez(cache, **{k: z[k] for r in recs for k in (r["id"], graphs.HASH_PREFIX + r["id"])})
    recs[0]["project"]["intro"]["blocks"] = [{"type": "paragraph",
                                              "content": [{"text": "Completely different intro text."}]}]
    n_before = len(graphs.parse_project(graphs.read_jsonl(SMOKE)[0]["project"]))
    assert len(graphs.parse_project(recs[0]["project"])) == n_before   # same section count
    embs = graphs.embed_sections(recs, cache)
    assert graphs.EMBED_STATS["encoded"] == 1 and graphs.EMBED_STATS["cached"] == 1
    with np.load(SMOKE_NPZ) as z:
        assert not np.allclose(embs[recs[0]["id"]][0], z[recs[0]["id"]][0], atol=1e-3)
    assert set(embs) == {r["id"] for r in recs}                     # hashes not returned
    old = os.path.join(TMP, "old.npz")                              # pre-hash cache: re-encoded once
    with np.load(SMOKE_NPZ) as z:
        np.savez(old, **{recs[1]["id"]: z[recs[1]["id"]]})
    graphs.embed_sections(recs[1:], old)
    assert graphs.EMBED_STATS["encoded"] == 1
    graphs.embed_sections(recs[1:], old)
    assert graphs.EMBED_STATS["encoded"] == 0


def fixture_similarities():
    """Non-adjacent similarities over the three full fixture projects (one graph each)."""
    recs = [{"id": f"fixture-{n}", "project": p} for n, p in fixture_projects().items()]
    embs = graphs.embed_sections(recs, os.path.join(TMP, "fixtures.npz"))
    sims = [graphs.non_adjacent_similarities(embs[r["id"]],
                                             [s["section_type"] for s in graphs.parse_project(r["project"])])
            for r in recs]
    return np.concatenate(sims)


def describe(v):
    shares = "  ".join(f">= {th}: {np.mean(v >= th):.1%}" for th in (0.5, 0.6, 0.7, 0.8))
    return (f"n={len(v)} min {v.min():.3f}  median {np.median(v):.3f}  p90 {np.percentile(v, 90):.3f}  "
            f"max {v.max():.3f}\n    share of pairs {shares}")


def main():
    tests = [test_parse_fixtures, test_parse_edge_cases, test_cache_hit_no_import]
    for t in tests:
        t()
        print("ok", t.__name__)
    X, A, mask, y, groups, meta, As = test_load_dataset_smoke()
    print("ok test_load_dataset_smoke")
    for t in (test_labels_groups_unlabeled, test_too_few_nodes, test_adjacency_unit, test_count_scaler,
              test_duplicate_ids_raise, test_duplicate_groups):
        t()
        print("ok", t.__name__)
    assert "sentence_transformers" not in sys.modules
    print("ok sentence_transformers never imported on the cache-hit path")

    # summary (computed before the cache-miss test, from the smoke cache)
    recs = graphs.read_jsonl(SMOKE)
    embs = graphs.embed_sections(recs, SMOKE_NPZ)
    sims = np.concatenate([graphs.non_adjacent_similarities(embs[r["id"]], [
        s["section_type"] for s in graphs.parse_project(r["project"])]) for r in recs])
    k = meta["n_nodes"].to_numpy()
    e_all = (A.sum((1, 2)) - k) / 2
    e_seq = (As.sum((1, 2)) - k) / 2
    with np.load(SMOKE_NPZ) as z:
        assert len(z.files) == 2 * len(recs)                        # array + text hash per id

    test_cache_miss_partial()
    print("ok test_cache_miss_partial")
    test_cache_stale_text()
    print("ok test_cache_stale_text")
    test_chunk_text()
    print("ok test_chunk_text")
    fsims = fixture_similarities()
    shutil.rmtree(TMP, ignore_errors=True)

    print("\n=== summary (smoke data: random subsets of 3 fixtures, meaningless labels) ===")
    print(f"graphs: {len(y)}   max_nodes: {mask.shape[1]}   nodes per graph: min {k.min()}, "
          f"median {int(np.median(k))}, max {k.max()}")
    print(f"feature length: {X.shape[2]}   labels: "
          f"{ {g: int((y == i).sum()) for i, g in enumerate(graphs.GRADES)} }   "
          f"distinct groups: {len(set(groups))}")
    print(f"undirected edges (no self-loops), edges='sequence': total {int(e_seq.sum())}, "
          f"per graph mean {e_seq.mean():.2f}")
    print(f"undirected edges (no self-loops), edges='all' @0.5: total {int(e_all.sum())}, "
          f"per graph mean {e_all.mean():.2f}  (similarity edges added: {int((e_all - e_seq).sum())})")
    print(f"non-adjacent pair cosine similarity, 60 smoke graphs: {describe(sims)}")
    print(f"non-adjacent pair cosine similarity, 3 full fixtures: {describe(fsims)}")
    print("ALL TESTS PASSED")


if __name__ == "__main__":
    main()
