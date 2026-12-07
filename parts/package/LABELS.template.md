# LABELS.md (template: fill every [PENDING] from the data pull, then save as data/LABELS.md)

make_zips.py refuses to build while any [PENDING] remains in data/LABELS.md.

## What a label is

Each record in `projects.jsonl` carries `label`: `{"grade": "A".."D", "source": ..., "evidence": ...}`
(A best, D worst) for the narrative flow of the project, or `null` when unlabeled.
`source` tells how the grade was made. Labels are not all human grades; see Label sources.

## Rubric (A to D)

[PENDING: the narrative-flow rubric behind the grades, A to D, quoted from the nw-project-writers
rules/eval files the data pull reports. Name the files and the rule or score fields used.]

| Grade | Meaning |
|---|---|
| A | [PENDING] |
| B | [PENDING] |
| C | [PENDING] |
| D | [PENDING] |

Binary task used in the notebook: flagged = C or D.

## Label sources

| `source` | How the grade was made | Trust | Count |
|---|---|---|---|
| human-blind-grade | Existing blind human narrative-flow grade in `nw-project-writers` (`eval/grades`, `eval/labels`) mapped to A-D | highest | [PENDING] |
| eval-full-nf-uncapped | Full eval's uncapped narrative-flow pass rate, recent projects only (legacy eval grades are never used); mapping unvalidated | [PENDING] | [PENDING] |
| v1-nextwork-rule | Don's rule: every v1 NextWork team project (`era: legacy`, `author_type: nextwork`) is grade A; any blind human grade is kept in `evidence` | rule, set by Don | [PENDING] |
| don-review | Don's grade from the labeling desk, merged by `parts/labels-merge/labels_merge.py`; the previous label is kept in `evidence` | highest | [PENDING] |
| don-first-gen-selection | Project Generator first generations (first draft, before editing) that Don selected and graded C or D himself, exported in the same record format (batch-20 onward, manifest `first_generation=true`) | high, Don's own grade | [PENDING] |

Not used: paid judge runs (`score --full`), and synthetic damaged copies of projects (corruption labels).
Don ruled them out: damage does not model real flow problems, and even swapping two steps makes a
project worse than B, so a damage-to-tier scale is wrong.

## Mapping from the source grade or score to A-D

[PENDING: the mapping Don approved (source field and value -> A, B, C, D).]

## Counts

| | A | B | C | D | unlabeled | total |
|---|---|---|---|---|---|---|
| nextwork, real | [PENDING] | [PENDING] | [PENDING] | [PENDING] | [PENDING] | [PENDING] |
| community, real | [PENDING] | [PENDING] | [PENDING] | [PENDING] | [PENDING] | [PENDING] |
| nextwork, generator first generations | [PENDING] | [PENDING] | [PENDING] | [PENDING] | [PENDING] | [PENDING] |

Review: [PENDING: which batches Don sampled and reviewed, and when.]

## Limits

[PENDING: state where the C and D projects come from (human grades, generator first generations),
and that automated labels are weaker than human grades.]
