# AI-570 export, batch 03: the rest of the complete public Projects

Generated 2026-12-05 by `ai570-pull` (herdr t15m), on ai570-lead's (t2t) instruction, relaying Don's pre-approval of free, read-only pulls up to 400 Projects. Read-only, as before: nothing in nw-project-writers was written, no paid scoring, no writes to NextWork systems.

## What is in this batch

- **43 records**: every eligible Project from the public catalogue that batch 02 did not take (`remaining_eligible` in `../_work/b2_summary.json`). The source and endpoints are the same as batch 02 (catalogue fetched 2026-12-05 20:09 UTC; raw files in `../_work/b2_raw/`). No new requests were made.
- With batches 01-03 the public catalogue is exhausted: 192 Projects = 26 already in batch 01 + 100 in batch 02 + 43 here + 21 with no Secret Mission + 2 with no Before You Go (*Set Up An AWS Account*, *Apply for Build & Brew*).
- Every record has all four required parts and a Before You Go. These are less deep than batch 02's, by Step count and block count.
- **Same title, different Project.** 2 records share a title with a batch 02 record but have a different id and different content: *Get Started with Claude Code* (`f27c129d`, twin `95804eb1`); *AI Security Scanner for Python* (`f038d600`, twin `7303f8f5`). They are included, and `manifest.csv`'s `same_title_as` names the twin. Keep each pair in one fold.

## Counts

**Label rule 2026-12-05 (Don, relayed by ai570-lead t2t).** Every v1 NextWork team Project (era `legacy` = `migratedFromV1: true`, author_type `nextwork`) is grade **A**, source `v1-nextwork-rule`, with any blind human grade kept in the evidence. Recent records use the mapping in batch 01's REPORT.md (blind human NF grade first, then full eval uncapped NF for recent Projects). Otherwise `null`.

| | count |
|---|---|
| author_type = nextwork | 43 |
| era = legacy | 25 |
| era = recent | 18 |
| grade = A | 25 |
| grade = B | 1 |
| grade = none | 17 |
| label source = human-blind-grade | 1 |
| label source = none | 17 |
| label source = v1-nextwork-rule | 25 |

By era and grade:

| era | A | B | C | D | none |
|---|---|---|---|---|---|
| recent | 0 | 1 | 0 | 0 | 17 |
| legacy | 25 | 0 | 0 | 0 | 0 |

By author_type and era:

| author_type | recent | legacy |
|---|---|---|
| nextwork | 18 | 25 |
| community | 0 | 0 |

Human grades in this batch: 2 (*Build an AI Chatbot with Amazon Bedrock*, *Do this before downloading any MCP or Skill*).

## Rules used

Same as batches 01-02. In short:
- **Era:** legacy = `migratedFromV1: true` in the API metadata.
- **Author:** `nextwork` if `kind` is `nextwork` or the owner owns Projects in nw-project-writers; otherwise `community`.
- **Labels:** see above.
- **Fields and mapping:** the full field table and the mapping thresholds are in `../batch-01/REPORT.md`.

## Five sample projects for Don to read

### Do this before downloading any MCP or Skill

- id: `e933f851-f343-4108-adbb-e62482dede58`
- url: https://nextwork.ai/projects/e933f851-f343-4108-adbb-e62482dede58
- version: v16, era: recent, author_type: nextwork
- label: **B** (human-blind-grade)
- evidence: Blind human grade 2026-10-28 (eval/grades/grades.jsonl), same content hash: narrative_flow 82/100, overall 82, tier typical. Note: "Great deliverables, but is a legacy project that violates some new LX rules". Thresholds A>=85, B>=78, C>=70, else D.

### Containerize a RAG API with Docker

- id: `1d9c4e8d-5bfc-5802-9aee-71f75545344b`
- url: https://nextwork.ai/projects/1d9c4e8d-5bfc-5802-9aee-71f75545344b
- version: v1, era: legacy, author_type: nextwork
- label: **A** (v1-nextwork-rule)
- evidence: v1 NextWork project (migratedFromV1: true); Don's rule 2026-12-05: v1 NextWork team projects are grade A.

### Get Started with Claude Code

- id: `f27c129d-947a-48d0-a4c6-8f2f461bc433`
- url: https://nextwork.ai/projects/f27c129d-947a-48d0-a4c6-8f2f461bc433
- version: v35, era: recent, author_type: nextwork
- label: null
- evidence: No human grade or full eval score on this version; label left null.

### Build an AI Triage Control Room

- id: `f77e3a7a-3b96-4738-904e-a891c945335a`
- url: https://nextwork.ai/projects/f77e3a7a-3b96-4738-904e-a891c945335a
- version: v11, era: recent, author_type: nextwork
- label: null
- evidence: No human grade or full eval score on this version; label left null.

### Build a Virtual Private Cloud

- id: `7f907ac7-2473-5c15-a8be-edb36581cdba`
- url: https://nextwork.ai/projects/7f907ac7-2473-5c15-a8be-edb36581cdba
- version: v1, era: legacy, author_type: nextwork
- label: **A** (v1-nextwork-rule)
- evidence: v1 NextWork project (migratedFromV1: true); Don's rule 2026-12-05: v1 NextWork team projects are grade A.

## Validation

Run: `python3 /Users/don/ai570-export/validate.py` (checks every batch present).

- `/Users/don/ai570-export/batch-01/projects.jsonl`: 50 lines
- `/Users/don/ai570-export/batch-02/projects.jsonl`: 100 lines
- `/Users/don/ai570-export/batch-03/projects.jsonl`: 43 lines
- Checks: every line parses as JSON; keys `id`, `title`, `url`, `version`, `author_type`, `era`, `project`, `label` present; `project` has intro, steps (list), secretMission, missionAccomplished; author_type and era in their enums; a label has grade A-D, source and evidence; no legacy record carries an eval-sourced label; ids unique across all batch files.
- Result: **PASS**, 0 problems

## Files

- `projects.jsonl`, `manifest.csv` (as batch 02, plus `same_title_as`).
- `../_work/build_b3.py`, `../_work/b3_summary.json`.
