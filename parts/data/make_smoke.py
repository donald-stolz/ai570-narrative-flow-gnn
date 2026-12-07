"""Build smoke-test data from the three fixture projects.

Writes smoke_projects.jsonl (60 records) and smoke_embeddings.npz next to this file.
TEST DATA ONLY: each record is a fixture with a random subset of its steps and a random grade
(label.source = "smoke-random"). The labels mean nothing; they exist to exercise the pipeline.
Records carry no `group` and an empty `url`, so each is its own group (the id) and grouped CV can
split 60 records, provided load_dataset is called with dup_threshold=None (same-fixture records
are near duplicates by construction); smoke metrics are therefore leaky by design.
"""

import copy
import json
import os
import random
import statistics

import graphs

HERE = os.path.dirname(os.path.abspath(__file__))
FIXTURES = os.path.join(HERE, "..", "fixtures")
OUT_JSONL = os.path.join(HERE, "smoke_projects.jsonl")
OUT_NPZ = os.path.join(HERE, "smoke_embeddings.npz")
N_RECORDS = 60
SEED = 42


def load_fixtures():
    fixtures = []
    for name in sorted(os.listdir(FIXTURES)):
        d = os.path.join(FIXTURES, name)
        if not os.path.isfile(os.path.join(d, "project.json")):
            continue
        with open(os.path.join(d, "project.json"), encoding="utf-8") as f:
            project = json.load(f)
        with open(os.path.join(d, "meta.json"), encoding="utf-8") as f:
            meta = json.load(f)
        fixtures.append((name, project, meta))
    return fixtures


def step_subset(rng, n_steps):
    """Indices of a random contiguous run or a random ordered subset of steps, at least 2."""
    k = rng.randint(2, n_steps)
    if rng.random() < 0.5:
        start = rng.randint(0, n_steps - k)
        return list(range(start, start + k))
    return sorted(rng.sample(range(n_steps), k))


def make_records(fixtures, n=N_RECORDS, seed=SEED):
    rng = random.Random(seed)
    records = []
    for i in range(n):
        name, project, meta = fixtures[i % len(fixtures)]
        keep = step_subset(rng, len(project["steps"]))
        p = {key: copy.deepcopy(project[key])
             for key in ("intro", "secretMission", "missionAccomplished", "beforeYouGo") if key in project}
        p["steps"] = [copy.deepcopy(project["steps"][j]) for j in keep]
        records.append({
            "id": f"smoke-{i:03d}",
            "title": f"{meta['title']} (smoke {i:03d}, steps {[j + 1 for j in keep]})",
            "url": "",       # a step subset is not the published page; a shared url would merge groups
            "version": meta.get("currentVersionId", ""),
            "author_type": "nextwork" if i % 2 == 0 else "community",
            "project": p,
            "label": {"grade": rng.choice(graphs.GRADES), "source": "smoke-random",
                      "evidence": "Random grade for pipeline smoke tests only; meaningless."},
        })
    return records


def truncation_check(records, model_name=graphs.MODEL_NAME):
    """Share of section chunks longer than the encoder's max_seq_length in word pieces."""
    from sentence_transformers import SentenceTransformer
    model = SentenceTransformer(model_name, device="cpu")
    chunks = sorted({c for r in records for s in graphs.parse_project(r["project"])
                     for c in graphs.chunk_text(s["text"], model.tokenizer)})
    cap = model.max_seq_length                          # 256 for all-MiniLM-L6-v2
    model.tokenizer.model_max_length = 10 ** 6          # measure full length without the warning
    lengths = [len(model.tokenizer(c, add_special_tokens=True, truncation=False)["input_ids"])
               for c in chunks]
    over = sum(L > cap for L in lengths)
    lost = sum(max(0, L - cap) for L in lengths) / sum(lengths)
    print(f"distinct chunks: {len(chunks)}; word pieces per chunk min {min(lengths)}, "
          f"median {statistics.median(lengths):.0f}, max {max(lengths)}; "
          f"over max_seq_length={cap}: {over} ({over / len(chunks):.1%}); "
          f"word pieces cut off: {lost:.1%} of all")


def main():
    fixtures = load_fixtures()
    assert len(fixtures) == 3, f"expected 3 fixtures, found {len(fixtures)}"
    records = make_records(fixtures)
    with open(OUT_JSONL, "w", encoding="utf-8") as f:
        for r in records:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(f"wrote {len(records)} records -> {OUT_JSONL}")

    if os.path.exists(OUT_NPZ):
        os.remove(OUT_NPZ)                     # rebuild from scratch so the cache matches the file
    embs = graphs.embed_sections(records, OUT_NPZ)
    counts = graphs.EMBED_STATS["chunk_counts"]
    print(f"embedded {len(embs)} records -> {OUT_NPZ}; chunks per section "
          f"min {min(counts)}, median {statistics.median(counts):.0f}, max {max(counts)} "
          f"(over {len(counts)} sections, at most {graphs.CHUNK_TOKENS} word pieces per chunk)")
    grades = [r["label"]["grade"] for r in records]
    print("smoke grades:", {g: grades.count(g) for g in graphs.GRADES})
    truncation_check(records)


if __name__ == "__main__":
    main()
