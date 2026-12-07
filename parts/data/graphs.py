"""Section graphs for NextWork projects: parser, embedding cache, graph builder, dataset loader.

Each project becomes a graph whose nodes are its sections, in reading order: intro, each step,
secretMission, missionAccomplished, beforeYouGo (empty sections are skipped). Node features are
a sentence embedding of the section text plus position, section type, length and block counts.
Edges join consecutive sections, the intro and missionAccomplished, and (edges="all") any other
pair of sections whose embeddings have cosine similarity >= sim_threshold.

Self-contained: numpy, pandas and the standard library; sentence-transformers is imported only
when some section embedding is missing from the cache.
"""

import bisect
import hashlib
import json
import os
import re

import numpy as np
import pandas as pd

GRADES = ["A", "B", "C", "D"]
SECTION_TYPES = ["intro", "step", "secretMission", "missionAccomplished", "beforeYouGo"]
SECTION_LABELS = {"intro": "Intro", "secretMission": "Secret mission",
                  "missionAccomplished": "Mission accomplished", "beforeYouGo": "Before you go"}
BLOCK_TYPES = ["paragraph", "heading", "code", "image", "validation", "quiz", "callout"]
EMB_DIM = 384
N_FEATURES = EMB_DIM + 1 + len(SECTION_TYPES) + 1 + len(BLOCK_TYPES)  # 398
MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"
CHUNK_TOKENS = 250     # the encoder truncates past 256 word pieces incl. [CLS]/[SEP]; sections are chunked
TITLED_BLOCKS = ("callout", "validation", "secretMission", "step")

EMBED_STATS = {}       # filled by embed_sections: cached / encoded ids, chunks per section


# ---------------------------------------------------------------- parsing

def _inline_text(nodes):
    """Concatenate the text of inline nodes (marks such as bold or code keep their text)."""
    return "".join(n.get("text", "") for n in nodes or [] if isinstance(n, dict)).strip()


def _walk(blocks, lines, counts):
    """Depth-first walk over a list of blocks, appending text lines and counting block types."""
    for b in blocks or []:
        if not isinstance(b, dict):
            continue
        t = b.get("type")
        if t:
            counts[t] = counts.get(t, 0) + 1
        if t in TITLED_BLOCKS and b.get("title"):
            lines.append(str(b["title"]).strip())
        if t == "secretMission" and b.get("teaser"):
            lines.append(str(b["teaser"]).strip())
        if isinstance(b.get("content"), list):            # paragraph, heading
            lines.append(_inline_text(b["content"]))
        if t == "code" and b.get("code"):
            lines.append(str(b["code"]).strip())
        if t == "image" and b.get("alt"):
            lines.append(str(b["alt"]).strip())
        for item in b.get("items") or []:                  # list items: inline content + nested blocks
            if isinstance(item, dict):
                lines.append(_inline_text(item.get("content")))
                _walk(item.get("blocks"), lines, counts)
        for tab in b.get("tabs") or []:                    # tabGroup tabs: label + blocks
            if isinstance(tab, dict):
                if tab.get("label"):
                    lines.append(str(tab["label"]).strip())
                _walk(tab.get("blocks"), lines, counts)
        _walk(b.get("blocks"), lines, counts)              # step, callout, validationBox, secretMission


def _section(name, section_type, blocks, title=None):
    lines, counts = [], {}
    _walk(blocks, lines, counts)
    lines = [ln for ln in lines if ln]
    if title and title.strip() and (not lines or lines[0] != title.strip()):
        lines.insert(0, title.strip())
    text = "\n".join(lines)
    return {"name": name, "section_type": section_type, "text": text,
            "word_count": len(text.split()), "block_counts": counts}


def parse_project(project):
    """Split a project's content JSON into section records, in reading order.

    Each record: name (display label), section_type, text, word_count, block_counts (dict of
    block type -> count over all nested blocks). Sections with no text are skipped.
    """
    sections = []
    if project.get("intro"):
        sections.append(_section("Intro", "intro", project["intro"].get("blocks")))
    for k, step in enumerate(project.get("steps") or [], start=1):
        title = (step.get("title") or "").strip()
        sections.append(_section(f"Step {k}: {title}", "step", step.get("blocks"), title=title))
    for key in ("secretMission", "missionAccomplished", "beforeYouGo"):
        if project.get(key):
            sections.append(_section(SECTION_LABELS[key], key, project[key].get("blocks")))
    return [s for s in sections if s["text"]]


# ---------------------------------------------------------------- embeddings

def chunk_text(text, tokenizer, max_tokens=CHUNK_TOKENS):
    """Split text into consecutive pieces of at most max_tokens word pieces (no overlap).

    Uses the encoder's own (fast) tokenizer. Cuts fall on word starts, so re-tokenising a piece
    gives the same word pieces; a single word longer than max_tokens is cut inside the word.
    """
    enc = tokenizer(text, add_special_tokens=False, return_offsets_mapping=True,
                    truncation=False, verbose=False)
    offsets, word_ids = enc["offset_mapping"], enc.word_ids()
    n = len(offsets)
    if n <= max_tokens:
        return [text]
    starts = [i for i in range(n) if i == 0 or word_ids[i] != word_ids[i - 1]]
    pieces, lo = [], 0
    while n - lo > max_tokens:
        k = bisect.bisect_right(starts, lo + max_tokens) - 1      # last word start <= lo + max
        cut = starts[k] if starts[k] > lo else lo + max_tokens       # one very long word: cut inside
        pieces.append(text[offsets[lo][0]:offsets[cut][0]].strip())
        lo = cut
    pieces.append(text[offsets[lo][0]:].strip())
    return [p for p in pieces if p] or [text]


def _l2(x):
    x = np.asarray(x, dtype=np.float32)
    norms = np.linalg.norm(x, axis=-1, keepdims=True)
    return (x / np.maximum(norms, 1e-12)).astype(np.float32)


HASH_PREFIX = "__sha256__"     # cache key of a record's section-text hash: HASH_PREFIX + id


def _text_hash(secs):
    return hashlib.sha256(json.dumps([s["text"] for s in secs]).encode("utf-8")).hexdigest()


def _load_cache(cache_path):
    """The .npz cache as a dict: id -> (n, 384) float32 and HASH_PREFIX + id -> hex digest str."""
    if cache_path and os.path.exists(cache_path):
        with np.load(cache_path, allow_pickle=False) as z:
            return {k: str(z[k]) if k.startswith(HASH_PREFIX) else z[k].astype(np.float32)
                    for k in z.files}
    return {}


def embed_sections(records, cache_path, model_name=MODEL_NAME, batch_size=64, sections=None):
    """Return {record id: (n_nodes, 384) float32}, one L2-normalised row per parsed section.

    Embeddings are read from the .npz cache at cache_path (one array per record id, plus a
    sha256 of the record's section texts under HASH_PREFIX + id); an id is encoded when it is
    missing, has no hash, or its hash or row count does not match the parsed sections, and the
    cache is written back. Each section is split into chunks of at most
    CHUNK_TOKENS word pieces (the encoder's tokenizer, no overlap), the chunk embeddings are
    mean-pooled, then L2-normalised.
    sentence-transformers is imported only when something must be encoded.
    `sections`, if given, is the list of parse_project outputs parallel to `records`.
    """
    if sections is None:
        sections = [parse_project(r["project"]) for r in records]
    cache = _load_cache(cache_path)
    out, todo = {}, []
    for rec, secs in zip(records, sections):
        rid = str(rec["id"])
        hit = cache.get(rid)
        if (hit is not None and hit.shape == (len(secs), EMB_DIM)
                and cache.get(HASH_PREFIX + rid) == _text_hash(secs)):
            out[rid] = hit
        else:
            todo.append((rid, secs))

    EMBED_STATS.clear()
    EMBED_STATS.update(cached=len(out), encoded=len(todo), chunk_counts=[])
    if todo:
        from sentence_transformers import SentenceTransformer  # lazy: not needed on a full cache hit
        model = SentenceTransformer(model_name, device="cpu")
        chunk_texts, owners = [], []                   # owners[i] = (todo index, section index)
        for ti, (_, secs) in enumerate(todo):
            for si, s in enumerate(secs):
                pieces = chunk_text(s["text"], model.tokenizer)
                EMBED_STATS["chunk_counts"].append(len(pieces))
                for c in pieces:
                    chunk_texts.append(c)
                    owners.append((ti, si))
        uniq = list(dict.fromkeys(chunk_texts))        # encode each distinct chunk once
        vecs = model.encode(uniq, batch_size=batch_size, convert_to_numpy=True,
                            normalize_embeddings=False, show_progress_bar=False)
        lookup = dict(zip(uniq, vecs))
        sums = [np.zeros((len(secs), EMB_DIM), np.float64) for _, secs in todo]
        nchunks = [np.zeros(len(secs)) for _, secs in todo]
        for text, (ti, si) in zip(chunk_texts, owners):
            sums[ti][si] += lookup[text]
            nchunks[ti][si] += 1
        for ti, (rid, secs) in enumerate(todo):
            emb = _l2(sums[ti] / nchunks[ti][:, None])
            out[rid] = emb
            cache[rid] = emb
            cache[HASH_PREFIX + rid] = np.array(_text_hash(secs))
        if cache_path:
            os.makedirs(os.path.dirname(os.path.abspath(cache_path)), exist_ok=True)
            np.savez_compressed(cache_path, **cache)
        print(f"embed_sections: {len(out) - len(todo)} cached, {len(todo)} encoded "
              f"({len(chunk_texts)} chunks, {len(uniq)} distinct) -> {cache_path}")
    return out


# ---------------------------------------------------------------- graph

def similarity_matrix(emb):
    """Cosine similarity between rows of emb (rows are L2-normalised first)."""
    e = _l2(emb)
    return (e @ e.T).astype(np.float32)


def _base_edges(section_types):
    """Sequence edges between consecutive nodes plus intro <-> missionAccomplished."""
    n = len(section_types)
    pairs = {(i, i + 1) for i in range(n - 1)}
    if "intro" in section_types and "missionAccomplished" in section_types:
        i, j = section_types.index("intro"), section_types.index("missionAccomplished")
        if i != j:
            pairs.add((min(i, j), max(i, j)))
    return pairs


def build_adjacency(emb, section_types, edges="all", sim_threshold=0.5):
    """(n, n) float32 0/1 adjacency: symmetric, self-loops, not normalised.

    edges="sequence": consecutive nodes and intro <-> missionAccomplished.
    edges="all": those plus non-adjacent pairs with cosine similarity >= sim_threshold.
    """
    if edges not in ("all", "sequence"):
        raise ValueError(f"edges must be 'all' or 'sequence', got {edges!r}")
    n = len(section_types)
    A = np.eye(n, dtype=np.float32)
    for i, j in _base_edges(list(section_types)):
        A[i, j] = A[j, i] = 1.0
    if edges == "all" and n > 1:
        S = similarity_matrix(emb)
        sim = (S >= sim_threshold) & (A == 0)
        A[sim] = 1.0
    return A


def non_adjacent_similarities(emb, section_types):
    """Cosine similarities of the pairs i < j that are not sequence or intro/conclusion edges."""
    n = len(section_types)
    base = _base_edges(list(section_types))
    S = similarity_matrix(emb)
    return np.array([S[i, j] for i in range(n) for j in range(i + 1, n) if (i, j) not in base],
                    dtype=np.float32)


def node_features(emb, sections):
    """(n, 398) float32: embedding, i/(n-1), section-type one-hot, log1p words, log1p block counts."""
    n = len(sections)
    X = np.zeros((n, N_FEATURES), np.float32)
    X[:, :EMB_DIM] = emb
    for i, s in enumerate(sections):
        c = EMB_DIM
        X[i, c] = i / (n - 1) if n > 1 else 0.0
        c += 1
        X[i, c + SECTION_TYPES.index(s["section_type"])] = 1.0
        c += len(SECTION_TYPES)
        X[i, c] = np.log1p(s["word_count"])
        c += 1
        X[i, c:c + len(BLOCK_TYPES)] = np.log1p([s["block_counts"].get(t, 0) for t in BLOCK_TYPES])
    return X


COUNT_COLS = slice(EMB_DIM + 1 + len(SECTION_TYPES), N_FEATURES)   # 390:398, log1p word + block counts


def fit_count_scaler(X, mask, idx):
    """Mean and std of the 8 count columns over the real nodes (mask == 1) of graphs idx; std 0 -> 1."""
    rows = X[idx][:, :, COUNT_COLS][mask[idx] == 1]
    std = rows.std(0)
    return {"mean": rows.mean(0).astype(np.float32),
            "std": np.where(std > 0, std, 1.0).astype(np.float32)}


def scale_counts(X, mask, scaler):
    """Copy of X with the count columns standardised by scaler; padding rows stay all zero."""
    mean = np.asarray(scaler["mean"], np.float32)
    std = np.asarray(scaler["std"], np.float32)
    Xs = np.array(X, np.float32, copy=True)
    Xs[..., COUNT_COLS] = (Xs[..., COUNT_COLS] - mean) / std * mask[..., None]
    return Xs


# ---------------------------------------------------------------- dataset

def read_jsonl(path):
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def _norm_title(title):
    return " ".join(re.sub(r"[^\w\s]", " ", str(title or "").lower()).split())


def _norm_url(url):
    return str(url or "").strip().rstrip("/")


def near_duplicate_pairs(meta, X, mask, threshold=0.95):
    """Pairs of records that look like the same project: mean-pooled section embeddings with
    cosine >= threshold (None: cosine not used), the same normalised title, or the same non-empty url.

    Returns DataFrame[id_a, id_b, cosine, same_title, same_url], one row per pair (a before b).
    """
    m = mask[..., None]
    pooled = _l2((X[:, :, :EMB_DIM] * m).sum(1) / np.maximum(m.sum(1), 1.0))
    S = pooled @ pooled.T
    titles = [_norm_title(t) for t in meta["title"]]
    urls = [_norm_url(u) for u in meta["url"]] if "url" in meta else [""] * len(meta)
    ids = meta["id"].tolist()
    rows = []
    for a in range(len(ids)):
        for b in range(a + 1, len(ids)):
            same_title = bool(titles[a]) and titles[a] == titles[b]
            same_url = bool(urls[a]) and urls[a] == urls[b]
            close = threshold is not None and S[a, b] >= threshold
            if close or same_title or same_url:
                rows.append({"id_a": ids[a], "id_b": ids[b], "cosine": float(S[a, b]),
                             "same_title": same_title, "same_url": same_url})
    return pd.DataFrame(rows, columns=["id_a", "id_b", "cosine", "same_title", "same_url"])


def _merge_groups(ids, groups, pairs):
    """Transitively merge groups joined by (id_a, id_b) pairs; each set takes its first group name."""
    parent = {g: g for g in groups}

    def find(g):
        while parent[g] != g:
            parent[g] = parent[parent[g]]
            g = parent[g]
        return g

    group_of = dict(zip(ids, groups))
    for a, b in zip(pairs["id_a"], pairs["id_b"]):
        ra, rb = find(group_of[a]), find(group_of[b])
        if ra != rb:
            parent[max(ra, rb)] = min(ra, rb)        # root stays the alphabetically first name
    return [find(g) for g in groups]


def load_dataset(path, embeddings_path="embeddings.npz", edges="all", sim_threshold=0.5,
                 max_nodes=None, dup_threshold=0.95):
    """Load projects.jsonl into padded graph tensors.

    Returns X (n, max_nodes, 398), A (n, max_nodes, max_nodes), mask (n, max_nodes) as float32,
    y (n,) int64 (GRADES index, -1 when unlabeled), groups (n,) str, and a meta DataFrame.
    A repeated id raises ValueError. Records sharing an explicit group, a non-empty url, a
    normalised title, or pooled-embedding cosine >= dup_threshold (None: off) share one group.
    """
    records = read_jsonl(path)
    seen = set()
    for r in records:
        rid = str(r["id"])
        if rid in seen:
            raise ValueError(f"project id {rid!r} appears more than once in {path}")
        seen.add(rid)
    sections = [parse_project(r["project"]) for r in records]
    for r, secs in zip(records, sections):
        if len(secs) < 3:
            raise ValueError(f"project {r.get('id')!r} parses to {len(secs)} nodes (need >= 3)")
    embs = embed_sections(records, embeddings_path, sections=sections)

    n_nodes = [len(s) for s in sections]
    if max_nodes is None:
        max_nodes = max(n_nodes)
    elif max(n_nodes) > max_nodes:
        raise ValueError(f"max_nodes={max_nodes} but a project has {max(n_nodes)} nodes")
    n = len(records)
    X = np.zeros((n, max_nodes, N_FEATURES), np.float32)
    A = np.zeros((n, max_nodes, max_nodes), np.float32)
    mask = np.zeros((n, max_nodes), np.float32)
    y = np.full(n, -1, np.int64)
    rows = []
    for g, (rec, secs) in enumerate(zip(records, sections)):
        k = len(secs)
        emb = embs[str(rec["id"])]
        types = [s["section_type"] for s in secs]
        X[g, :k] = node_features(emb, secs)
        A[g, :k, :k] = build_adjacency(emb, types, edges=edges, sim_threshold=sim_threshold)
        mask[g, :k] = 1.0
        label = rec.get("label") or None
        grade = label.get("grade") if label else None
        if label is not None:
            if grade not in GRADES:
                raise ValueError(f"project {rec.get('id')!r} has grade {grade!r}, not one of {GRADES}")
            y[g] = GRADES.index(grade)
        rows.append({
            "id": str(rec["id"]), "title": rec.get("title"),
            "group": str(rec.get("group") or rec["id"]),
            "author_type": rec.get("author_type"),
            "label_source": label.get("source") if label else None,
            "grade": grade, "n_nodes": k,
            "n_words": int(sum(s["word_count"] for s in secs)),
            "text": "\n".join(s["text"] for s in secs),
            "section_names": [s["name"] for s in secs],
            "url": rec.get("url") or "",
        })
    meta = pd.DataFrame(rows, columns=["id", "title", "group", "author_type", "label_source", "grade",
                                       "n_nodes", "n_words", "text", "section_names", "url"])
    for col in ("grade", "label_source"):       # keep None (pandas 3 would turn it into NaN)
        meta[col] = pd.Series([r[col] for r in rows], dtype=object)
    pairs = near_duplicate_pairs(meta, X, mask, threshold=dup_threshold)
    meta["group"] = _merge_groups(meta["id"].tolist(), meta["group"].tolist(), pairs)
    groups = np.array(meta["group"].tolist(), dtype=str)
    return X, A, mask, y, groups, meta
