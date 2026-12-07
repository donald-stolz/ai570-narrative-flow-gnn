# AI-570 export, batch 02: the most complete public Projects

Generated 2026-12-05 by the `ai570-pull` agent (herdr t15m). Read-only, as for batch 01: nothing in nw-project-writers was written, no paid scoring, no `score --full`, no pushes, no writes to site drafts, Notion or Linear.

## Source: the public NextWork API, not a database connection

I did not find credentials for a read-only database in nw-project-writers. It has no DB config, and eval reads Projects only through the public API. My one look at the MCP server config for a database connection was blocked by the permission classifier, so I did not use one. This batch comes from the same **read-only public endpoints `eval`'s `pull` uses**: plain GETs, no auth, no personal data sent.

- `GET https://nextwork.ai/api/v1/explore/catalogue` (2026-12-05 20:09 UTC): "All NextWork projects. Ever.", **192 public Projects**. The raw file is `../_work/catalogue.json`.
- For each one: `GET /api/v1/projects/<id>` (metadata) and `GET /api/v1/projects/<id>/versions/<currentVersionId>/content` (Version Content, stored unmodified as `project`). All 192 fetched, 0 failures. The raw files are in `../_work/b2_raw/<id>/`.

**Gap: community Projects.** Using the author rule below, the public catalogue holds only **2** community-owned Projects. One is complete and included (*Build an AI Research Agent in n8n*). The other has no Secret Mission. Most learner-made Projects are not listed publicly, so a real NextWork/community mix needs the read-only database (Firestore) or another listing of community Projects. **This is the one thing I need from Don** before batch 3: a read-only route to community Projects, or confirmation that a NextWork-only dataset is fine.

## Selection: "most complete content first"

1. Leave out batch 01: 26 Projects with the same id. Titles were also compared (normalised), and none matched under another id.
2. Leave out content with a required part missing: 21 have no `secretMission` key at all. Two more (*Set Up An AWS Account*, *Apply for Build & Brew*) have no `beforeYouGo`. eval's input schema rejects that, and they would rank below the cut anyway.
3. Rank the 143 eligible Projects by a completeness key, in order:
   - (a) how many of the four required parts are substantive: Intro has 3 or more blocks, 3 or more Steps have 3 or more blocks each, Secret Mission has 3 or more blocks, Mission Accomplished has 2 or more blocks;
   - (b) Before You Go present;
   - (c) the number of non-empty Steps (capped at 12);
   - (d) the total block count.
4. Take the top **100**. Every chosen Project has all four parts and a Before You Go, and so do the 43 eligible Projects left over. That means the cut fell on depth (key (c) and (d)): the last one in has 5 non-empty Steps and 373 blocks. The leftovers are listed in `../_work/b2_summary.json` (`remaining_eligible`) for batch 3.

**Author rule:** `nextwork` if the API `kind` is `nextwork`, or if the owner is one of the 8 accounts that own Projects in nw-project-writers (NextWork's writers, who publish Project Generator output under their own accounts, `kind: learner`). Everything else is `community`. Owner ids are not exported.

## Counts

**Label rule 2026-12-05 (Don, relayed by ai570-lead t2t).** Every v1 NextWork team Project (era `legacy`, i.e. `migratedFromV1: true`, and author_type `nextwork`) gets grade **A**, source `v1-nextwork-rule`. Where a blind human grade existed, it stays in the evidence. This rule comes before the mapping below and replaces the legacy proposal for NextWork v1 Projects. `validate.py` checks both directions: every legacy nextwork record carries this label, and no other record does.

| | count |
|---|---|
| author_type = community | 1 |
| author_type = nextwork | 99 |
| era = legacy | 74 |
| era = recent | 26 |
| grade = A | 75 |
| grade = B | 3 |
| grade = none | 22 |
| label source = human-blind-grade | 4 |
| label source = none | 22 |
| label source = v1-nextwork-rule | 74 |

By era and grade:

| era | A | B | C | D | none |
|---|---|---|---|---|---|
| recent | 1 | 3 | 0 | 0 | 22 |
| legacy | 74 | 0 | 0 | 0 | 0 |

By author_type and era:

| author_type | recent | legacy |
|---|---|---|
| nextwork | 25 | 74 |
| community | 1 | 0 |

Recent records are labelled only from blind human grades (no full eval scores fall in this batch). Every legacy record is NextWork and so gets `v1-nextwork-rule` A. Two of them (CodeBuild, S3 with Terraform) also had a blind human grade of C on the same content hash, and that grade is kept in their evidence.

## Recent vs legacy: the rule used

Same as batch 01: **legacy = `migratedFromV1: true` in the API metadata**. That is the repo's "older three-track Project", the 4 `multiTrack` fixtures in `eval/fixtures/real/sources.json`. eval's structural `run.legacy` (blocks hidden on High) is recorded in `manifest.csv` (`era_signals`) but does not decide alone. In this batch it agrees with `migratedFromV1` on every record (0 recent records carry it).

Cross-checks:
- id version against era: uuid5 + legacy 66, uuid4 + recent 26, uuid4 + legacy 8, uuid5 + recent 0. The 8 uuid4 legacy Projects were created in May 2026 (Git series, Remotion, Paper, Linear Agents, Gemini email) and migrated later. So the id version is not a safe rule, and the API flag is.
- Of the 26 recent Projects, 9 have an `outlineSessionId` (made with the Project Generator). The rest are hand-written v2 Projects from June to September 2026. If Don wants "legacy" to mean "before the current patterns", that is the alternative cutoff (see batch 01's note on *Do this before downloading any MCP or Skill*).

## Grade and rule fields; mapping to A-D

Unchanged from batch 01 (`../batch-01/REPORT.md` has the full field table). In short:
- **Narrative-flow fields:** eval `report.json` `scores.groups.narrative_flow` plus NF `results[]` (sub-groups Tone, Structure and progression, Tracks; about 108 Rules); human `grades.jsonl` `groups.narrative_flow`; NF unit labels in `eval/labels/` (ST-5, ST-12, SM-4, PD-1, visible-delta cadence).
- **Mapping, applied in order:**
  1. Blind human grade NF: **A >= 85, B 78-84, C 70-77, D < 70**. Any era, since it is not eval output.
  2. Full eval score, recent only, uncapped NF pass rate: **A >= 78, B 72-77.9, C 66-71.9, D < 66**. Unvalidated. Not triggered in this batch.
  3. Otherwise `null`.
- The capped NF score is saturated at 49 by Hard fails, and the free checks-only NF rate correlates negatively with human NF (rho = -0.38, n = 12). So checks-only values are in `manifest.csv` as features but are **not** mapped. I ran checks-only on all 192 Projects in process, with no judge and nothing written to the repo.

## Proposal for legacy Projects

*Superseded for NextWork v1 Projects by the label rule of 2026-12-05 (see Counts). Kept for any community legacy Projects and as background.*

This batch is **74 of 100 legacy**. The most complete public Projects are mostly the migrated AWS and cloud series. So the legacy question matters more here than in batch 01:

1. **Human blind grades first.** Two are already in (CodeBuild C, S3 Terraform C). Don could blind-grade about 15 more legacy Projects with `npm run grade` (free). Pick across the completions range in `manifest.csv`, so the legacy era has its own gold set.
2. **Corruption labels.** Use the legacy originals as well-formed sources: shuffle Steps, drop the Intro or Mission Accomplished, splice in another Project's Step (Farag et al. 2018). Label each copy by its damage level relative to the source, not with an absolute grade. Keep a source and its copies in one fold. With 74 legacy sources here, this gives enough C/D examples without trusting eval.
3. **`completions` as a feature only.** It is in `manifest.csv` (top: *Host a Website on Amazon S3*, 4968). It is evidence the Project worked for learners, not a narrative-flow grade.
4. Do not map legacy eval scores. `validate.py` fails any legacy record with an `eval*` label source.

## Five sample projects for Don to read

### Triage Incidents with LangGraph

- id: `99102f24-d8e5-4201-add1-8b6e97e75030`
- url: https://nextwork.ai/projects/99102f24-d8e5-4201-add1-8b6e97e75030
- version: v17, era: recent, author_type: nextwork
- label: **A** (human-blind-grade)
- evidence: Blind human grade 2026-10-28 (eval/grades/grades.jsonl), same content hash: narrative_flow 86/100, overall 85, tier typical. Note: "Good but unsuccessful project, probably a bit large for completion". Thresholds A>=85, B>=78, C>=70, else D.

### Engineer Reliable AI Solutions

- id: `8f437714-0223-4f44-8b12-5b717b58a3d8`
- url: https://nextwork.ai/projects/8f437714-0223-4f44-8b12-5b717b58a3d8
- version: v7, era: recent, author_type: nextwork
- label: **B** (human-blind-grade)
- evidence: Blind human grade 2026-10-28 (eval/grades/grades.jsonl), same content hash: narrative_flow 82/100, overall 79, tier typical. Thresholds A>=85, B>=78, C>=70, else D.

### Continuous Integration with CodeBuild

- id: `92664c9b-5395-50c5-82bc-e72e574a6140`
- url: https://nextwork.ai/projects/92664c9b-5395-50c5-82bc-e72e574a6140
- version: v1, era: legacy, author_type: nextwork
- label: **A** (v1-nextwork-rule)
- evidence: v1 NextWork project (migratedFromV1: true); Don's rule 2026-12-05: v1 NextWork team projects are grade A. Human blind grade: C (Blind human grade 2026-10-28 (eval/grades/grades.jsonl), same content hash: narrative_flow 74/100, overall 75, tier typical. Note: "Good example of a popular/succesful project, but it experiments with structure outside of the standard rules/patterns". Thresholds A>=85, B>=78, C>=70, else D.)

### Build an AI Research Agent in n8n

- id: `cee7f989-04ca-4a77-94fe-31d9fb9b883e`
- url: https://nextwork.ai/projects/cee7f989-04ca-4a77-94fe-31d9fb9b883e
- version: v1, era: recent, author_type: community
- label: null
- evidence: No human grade or full eval score on this version; label left null.

### Host a Website on Amazon S3

- id: `70e2d059-31ab-5f67-8c58-f5edbd451140`
- url: https://nextwork.ai/projects/70e2d059-31ab-5f67-8c58-f5edbd451140
- version: v1, era: legacy, author_type: nextwork
- label: **A** (v1-nextwork-rule)
- evidence: v1 NextWork project (migratedFromV1: true); Don's rule 2026-12-05: v1 NextWork team projects are grade A.

## Validation

Run: `python3 /Users/don/ai570-export/validate.py` (checks every batch present).

- `/Users/don/ai570-export/batch-01/projects.jsonl`: 50 lines
- `/Users/don/ai570-export/batch-02/projects.jsonl`: 100 lines
- Checks: every line parses as JSON; keys `id`, `title`, `url`, `version`, `author_type`, `era`, `project`, `label` present; `project` has intro, steps (list), secretMission, missionAccomplished; author_type and era in their enums; a label has grade A-D, source and evidence; no legacy record carries an eval-sourced label; ids unique across all batch files.
- Result: **PASS**, 0 problems

## Files

- `projects.jsonl`: the records (spec format).
- `manifest.csv`: per record, the versionId, `kind`, author rule, era and its signals, uuid version, created/published dates, `outlineSession`, catalogue `completions`, label source, human NF, checks-only NF rate and fails, content hash, and completeness counts.
- `../validate.py`: run it after each batch.
- `../_work/`: `fetch_b2.py`, `build_b2.py`, `b2_summary.json` (exclusions, leftovers for batch 3), raw API responses.
