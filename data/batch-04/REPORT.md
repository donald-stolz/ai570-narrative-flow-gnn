# AI-570 export, batch 04: NextWork Projects outside the public catalogue

Generated 2026-12-05 by `ai570-pull` (herdr t15m), on ai570-lead's (t2t) instruction (option 1). Read-only: nothing in nw-project-writers was written, no paid scoring, no writes to NextWork systems.

## Source

- The public sitemap (`robots.txt` -> `https://nextwork.ai/sitemap.xml?part=pages-1`) lists 8450 public `/projects/<id>` pages. 8258 of them are not in the explore catalogue that batches 02-03 used. The other explore endpoints (home, featured, trending, shelves, stats, news) list no Project beyond the catalogue's 192.
- ai570-community (t15s) is the only fetcher of those ids, so each id is fetched once. It wrote the **staff-owned** ones it found (owners who own Projects in nw-project-writers) to `../_work/staff_ids.jsonl`: 57 lines of `{id, meta, raw_dir}`.
- This batch reuses its raw files: **0 new requests**. Each `project.json`'s `projectVersionId` matches `meta.currentVersionId` (checked for all 57). Copies are in `../_work/b4_raw/<id>/`.
- Nothing was left out: 57 of 57 are in. None was in an earlier batch, and every one has all four required parts.

## What is in this batch

- **57 records**, all `author_type: nextwork`, all public, created 2026-06-03 to 2026-12-04. 53 of them have an `outlineSessionId` (made with the Project Generator). They are NextWork writers' Projects published under their own accounts (`kind: learner`), but not listed in the explore catalogue.
- None is `migratedFromV1`, so all are recent and none gets the v1 rule.
- None has a blind human grade or a full eval score on its content hash, so **every label is null**. The checks-only NF rate is in `manifest.csv` as a feature (not a label; see batch 01's REPORT.md).
- One record has no Before You Go (allowed by the record format; `has_beforeYouGo` in `manifest.csv`).
- No title matches a record in batches 01-03 (`same_title_as` is empty).

## Counts

**Label rule 2026-12-05.** v1 NextWork team Projects (legacy + nextwork) are A (`v1-nextwork-rule`). There are none in this batch. Recent records use batch 01's mapping (blind human NF grade, then full eval uncapped NF). Otherwise `null`.

| | count |
|---|---|
| author_type = nextwork | 57 |
| era = recent | 57 |
| grade = none | 57 |
| label source = none | 57 |

By era and grade:

| era | A | B | C | D | none |
|---|---|---|---|---|---|
| recent | 0 | 0 | 0 | 0 | 57 |
| legacy | 0 | 0 | 0 | 0 | 0 |

By author_type and era:

| author_type | recent | legacy |
|---|---|---|
| nextwork | 57 | 0 |
| community | 0 | 0 |

## Five sample projects for Don to read

(The largest, the smallest, a median one, one not made with the Project Generator, and the one with no Before You Go.)

### Bedrock Least-Privilege Model Decision

- id: `80c3443d-11ba-4090-b10d-ce9fc77a0b8d`
- url: https://nextwork.ai/projects/80c3443d-11ba-4090-b10d-ce9fc77a0b8d
- version: v3, era: recent, author_type: nextwork
- label: null
- evidence: No human grade or full eval score on this version; label left null.

### Grandma's First ChatGPT Poster

- id: `32295bd2-aa67-48fa-920d-48286e37b6b8`
- url: https://nextwork.ai/projects/32295bd2-aa67-48fa-920d-48286e37b6b8
- version: v11, era: recent, author_type: nextwork
- label: null
- evidence: No human grade or full eval score on this version; label left null.

### Build an AI Coach for Your Swing

- id: `697fc133-ec40-4e30-bbd9-aea46d0980b6`
- url: https://nextwork.ai/projects/697fc133-ec40-4e30-bbd9-aea46d0980b6
- version: v1, era: recent, author_type: nextwork
- label: null
- evidence: No human grade or full eval score on this version; label left null.

### Automate Customer Support Triage

- id: `20cabb08-0dc2-4afe-ac07-b2afd43085b3`
- url: https://nextwork.ai/projects/20cabb08-0dc2-4afe-ac07-b2afd43085b3
- version: v28, era: recent, author_type: nextwork
- label: null
- evidence: No human grade or full eval score on this version; label left null.

### Set Up Your AI Agent Team on Bitts

- id: `24cebe35-5e8e-4a0b-b437-4bedf700432a`
- url: https://nextwork.ai/projects/24cebe35-5e8e-4a0b-b437-4bedf700432a
- version: v2, era: recent, author_type: nextwork
- label: null
- evidence: No human grade or full eval score on this version; label left null.

## Validation

Run: `python3 /Users/don/ai570-export/validate.py` (checks every batch present).

- `/Users/don/ai570-export/batch-01/projects.jsonl`: 50 lines
- `/Users/don/ai570-export/batch-02/projects.jsonl`: 100 lines
- `/Users/don/ai570-export/batch-03/projects.jsonl`: 43 lines
- `/Users/don/ai570-export/batch-04/projects.jsonl`: 57 lines
- `/Users/don/ai570-export/batch-10/projects.jsonl`: 100 lines
- `/Users/don/ai570-export/batch-11/projects.jsonl`: 58 lines
- Checks: every line parses as JSON; keys `id`, `title`, `url`, `version`, `author_type`, `era`, `project`, `label` present; `project` has intro, steps (list), secretMission, missionAccomplished; author_type and era in their enums; a label has grade A-D, source and evidence; no legacy record carries an eval-sourced label; ids unique across all batch files.
- Result: **PASS**, 0 problems

## Files

- `projects.jsonl`, `manifest.csv` (as batch 03, plus `visibility`).
- `../_work/build_b4.py` (`fetch`, `jobs`, `build`), `../_work/b4_summary.json`, `../_work/b4_probe/` (sitemap and explore probe, id lists).
