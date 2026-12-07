# LABELS.md: how the narrative-flow grades in `projects.jsonl` were made

## What a label is

Each record in `projects.jsonl` carries `label`: `{"grade": "A".."D", "source": ..., "evidence": ...}`
(A best, D worst) for the narrative flow of the project, or `null` when the project is unlabeled.
`source` tells how the grade was made, and `evidence` holds the note or score behind it.
Of the 450 projects, 188 are labeled and 262 are not. The notebook trains and tests on the 188.

## Rubric (A to D)

Narrative flow asks one question: does the main path build the one thing the project promises?
Each step should make or use that thing, and the promise should be delivered by the last numbered
step. Setup, pasted code, sample data, voice, length and typos do not lower a grade on their own.

| Grade | Meaning |
|---|---|
| A | The promise is kept, and every main step except one setup step builds toward it. No weak spots. |
| B | The promise is kept and the steps mostly build toward it, with one kind of weak spot. |
| C | The promise is kept and at least half the steps build toward it, with two or more kinds of weak spot. |
| D | The promise is not kept in the main path, or fewer than half of the main steps build toward it. |

Weak spots are whole steps of one of these kinds: a second setup step, a filler step (chores,
re-checks, quizzes, drills, tangents), work that is thrown away, a rigged failure, a fix that waits
behind an unrelated step, a prescribed input on a personal promise, or broken step order. Broken
content the learner can see (a removal notice, an unfilled placeholder, an empty step) makes the
grade C at best.

Binary task used in the notebook: flagged = C or D.

## Label sources

| `source` | How the grade was made | Count |
|---|---|---|
| `don-review` | Donald Stolz's own grade, given on a labeling page built for this project. For some projects he confirmed a grade proposed from the project's outline; those say so in `evidence`. | 51 |
| `human-blind-grade` | An existing blind human narrative-flow score (0-100) from NextWork's project review, mapped to A-D. | 11 |
| `eval-full-nf-uncapped` | NextWork's automated project evaluation: the share of narrative-flow rules passed, mapped to A-D. Used for recently written projects only. Weaker than a human grade. | 26 |
| `v1-nextwork-rule` | A rule set by Donald Stolz: every project written by the NextWork team for version 1 of the platform (`era: legacy`, `author_type: nextwork`) is grade A. These were hand-written and reviewed before release. | 100 |

## Mapping from a score to A-D

- `human-blind-grade`: narrative-flow score A >= 85, B 78-84, C 70-77, D < 70.
- `eval-full-nf-uncapped`: narrative-flow rule pass rate A >= 78%, B 72-77.9%, C 66-71.9%, D < 66%.
  The cut points sit near the quartiles of the available scores and were not validated against
  human grades.

## Counts

| Author type | A | B | C | D | unlabeled | total |
|---|---|---|---|---|---|---|
| nextwork | 118 | 24 | 11 | 8 | 88 | 249 |
| community | 1 | 6 | 2 | 18 | 174 | 201 |
| all | 119 | 30 | 13 | 26 | 262 | 450 |

## Not used

- **Grades from large language models.** We tested them as a way to label the 262 unlabeled
  projects: several models graded held-out human-labeled projects with the rubric above. Their
  exact agreement with the human grade stayed below 45% in every one of ten rounds, under the 61% we required,
  so no model-written grade is in this file.
- **Damaged copies of projects** (for example, shuffled steps) as C or D examples. Damage does not
  look like a real flow problem.

## Limits

- The dataset is small and uneven: 119 A, 30 B, 13 C, 26 D.
- Grade and author type are tied together. 100 of the 119 A grades come from the v1 rule and are
  all NextWork projects, and 18 of the 26 D grades are community projects. A model can score well
  by learning who wrote a project. The notebook reports an "author type only" reference row and
  results inside each author type for that reason.
- `group` on a community record is a number for its author (`owner:<n>`), so that all projects by
  one author stay on the same side of every split. No author names are in the file.
