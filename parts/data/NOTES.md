# parts/data: choices INTERFACE.md does not settle

The module is `graphs.py`. It is self-contained and imports nothing from `parts/`. Run `python make_smoke.py && python test_graphs.py` in the course venv.

## Parsing (`parse_project`)

- **Section text.** The parser walks blocks depth-first and collects these, one line each:
  - inline `content` text from paragraphs, headings and list items (the text inside bold, code and variable marks is kept)
  - `code` from code blocks
  - `alt` from images
  - `title` from callout, validation, step and secretMission blocks
  - the secretMission `teaser`
  - tab `label`s

  It recurses into `blocks` (step, callout, validationBox, secretMission), into tabGroup `tabs[].blocks`, and into list `items[].blocks`. Mark nodes are never treated as blocks. Quiz and videoEmbed blocks add no text.
- **Step titles.** A step's text starts with `steps[k].title` unless the step block's own title is already that line. The display name is `Step k: <steps[k].title>`, where k is the 1-based position in the record's `steps` list (smoke records with a step subset are renumbered 1..m). In the video research fixture, 5 of the 6 step-block titles differ from `steps[].title`. Both are kept in the text, and the name uses `steps[].title`.
- **Empty sections.** A section with no text is dropped. The `>= 3 nodes` check runs after that.
- **`word_count`** is `len(text.split())` over the whole section text, code included.
- **`block_counts`** counts every block `type` met in the walk, at any depth (e.g. `tabGroup`, `list`, `step`, `validationBox` too). The feature vector uses only the 7 types INTERFACE.md lists.

## Embeddings (`embed_sections`)

- **Chunking.** The model card says "By default, input text longer than 256 word pieces is truncated." (`~/.cache/huggingface/hub/models--sentence-transformers--all-MiniLM-L6-v2/snapshots/1110a243fdf4706b3f48f1d95db1a4f5529b4d41/README.md`, line 115). `chunk_text(text, tokenizer)` splits each section, with the encoder's own tokenizer (`model.tokenizer`), into consecutive pieces of at most `CHUNK_TOKENS = 250` word pieces, with no overlap. That leaves room for [CLS]/[SEP] within the 256 limit. Cuts fall on word starts, so re-tokenising a piece gives back the same word pieces. A single word longer than 250 pieces is cut inside the word. The chunk vectors are mean-pooled and then L2-normalised. Identical chunks are encoded only once. The tokenizer is used only inside the lazy encode path, so a full cache hit still never imports `sentence_transformers`.
- **Chunk statistics** (smoke data, from `make_smoke.py`):
  - Chunks per section: min 1, median 6, max 63, over 469 sections.
  - Of the 273 distinct chunks, 0 exceed 256 word pieces including [CLS]/[SEP]. Lengths run from min 9 to max 252, with a median of 252, and 0.0% of word pieces are cut off.
  - `test_chunk_text` checks that every chunk is at most 250 pieces and that the chunks of a section add up to the section's piece count. It uses the longest fixture section, a 600-word text and a 5000-character single word.
- An earlier version used 180-word chunks. That cut off 7.8% of word pieces (49.6% of chunks went over 256), so it was replaced.
- **Cache format.** An `.npz` file with one float32 array `(n_nodes, 384)` per record id plus, under `HASH_PREFIX + id` (`"__sha256__<id>"`), the SHA-256 of the JSON list of that record's section texts. An id is re-encoded when it is missing, when its row count differs from the parsed section count, or when the hash differs or is absent, so changed text is re-embedded even when the section count is unchanged, and a pre-2026-12-05 cache (no hashes) is re-encoded once. `embed_sections` returns only the arrays.
- **Import and device.** `sentence_transformers` is imported only when something has to be encoded (`test_cache_hit_no_import` checks `sys.modules`). The device is `cpu`.
- **`EMBED_STATS`** (a module dict) records `cached`, `encoded` and `chunk_counts` from the last call. `chunk_counts` has one entry per encoded section and is empty on a full cache hit. The tests use it.
- **Network.** Loading the model triggers an unauthenticated Hugging Face Hub check even though the model is cached. Setting `HF_HUB_OFFLINE=1` would avoid it. This was not changed.

## Graph and dataset (`build_adjacency`, `load_dataset`)

- **intro <-> missionAccomplished** edge: added only when both sections survive parsing. "Non-adjacent" in the similarity rule means not already joined by a sequence edge or the intro/MA edge.
- **`max_nodes`.** When it is given and smaller than the largest graph, `load_dataset` raises `ValueError` and does not truncate.
- **Labels.** A grade outside A–D raises `ValueError`. `label: null` gives `y = -1`, and `meta.grade` and `meta.label_source` are `None`. These two columns are object dtype, because pandas 3 would otherwise turn None into NaN.
- **Paths.** `embeddings_path` is used as given, relative to the working directory, not to the jsonl.
- **Helper.** `non_adjacent_similarities(emb, section_types)` was added for the threshold summary.

## Similarity threshold

The default stays at 0.5, as the interface sets it. The notebook searches 0.6, 0.7 and 0.8.

These numbers come from `test_graphs.py`, using the smoke cache and the 3 full fixtures, with word-piece chunks. Cosine similarities of non-adjacent pairs:

| Set | Pairs | Min | Median | p90 | Max | ≥ 0.5 | ≥ 0.6 | ≥ 0.7 | ≥ 0.8 |
|---|---|---|---|---|---|---|---|---|---|
| 3 full fixtures | 124 | 0.122 | 0.588 | 0.765 | 0.871 | 75.8% | 46.0% | 21.0% | 4.0% |
| 60 smoke graphs | 1219 | 0.122 | 0.588 | 0.765 | 0.871 | 76.6% | 45.3% | 22.1% | 3.8% |

At 0.5, edges="all" makes most graphs nearly complete. Over the 60 smoke graphs there are 1403 undirected edges, against 469 with sequence edges only. Mean-pooling many chunks pulls section vectors toward a shared "tutorial" direction, which raises the similarities.

## Smoke data (`make_smoke.py`)

- **Construction.** 60 records with `random.Random(42)`, cycling through the 3 fixtures (20 each). Each record keeps intro, secretMission, missionAccomplished and beforeYouGo. A coin flip then picks either a contiguous run of steps or an ordered random subset, of size uniform in 2..n_steps. Each record gets a random grade A–D and `label.source = "smoke-random"`. `author_type` alternates nextwork/community, starting with nextwork.
- **Groups.** Smoke records carry no `group`, so each record is its own group (the id), and `StratifiedGroupKFold(5)` can split them. Records built from the same fixture share source text across groups, so any metric on smoke data is leaky by design and means nothing.
- **Grades** came out A 17, B 14, C 13, D 16.

## 2026-12-05 review fixes

- **Count scaling.** `COUNT_COLS = slice(390, 398)` (log1p word count plus the 7 block counts). `fit_count_scaler(X, mask, idx)` takes mean and std over the real nodes (`mask == 1`) of graphs `idx` only; a zero std becomes 1. `scale_counts` returns a float32 copy, changes only those columns, and multiplies by the mask so padding rows stay zero. It also accepts the scaler with list values (as stored in JSON).
- **Duplicate control.** `load_dataset` raises `ValueError` on a repeated `id`. Groups that share a non-empty url (trailing `/` ignored), a normalised title (lower case, punctuation removed, whitespace collapsed), or a mean-pooled embedding cosine `>= dup_threshold` (default 0.95; `None` turns only the cosine rule off) are merged transitively, and each merged set takes its alphabetically first group name. `meta` gains a `url` column. `near_duplicate_pairs(meta, X, mask, threshold=0.95)` lists the matching pairs.
- **Smoke mode.** Smoke records are step subsets of 3 fixtures, so same-fixture pairs are near duplicates by construction: pooled cosine has min 0.938 and median 0.982, and 97% of pairs are `>= 0.95` (the cross-fixture max is 0.605). The cosine rule would merge 60 records into 3 groups and break 5-fold grouped CV. For that reason `make_smoke.py` now writes `url: ""` (a step subset is not the published page), and **the notebook must pass `dup_threshold=None` to every `load_dataset` call in smoke mode**, i.e. `load_dataset(DATA_PATH, EMB_PATH, ..., dup_threshold=None if SMOKE else 0.95)`. The id, url and title checks stay on, and real data keeps the 0.95 default. This keeps smoke metrics leaky, which they already were.
