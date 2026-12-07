# AI-570 export, batch 01: projects in nw-project-writers

Generated 2026-12-05 by the `ai570-pull` agent (herdr t15m). Read-only against the repo: nothing in `/Users/don/nw-project-writers` was written (`git status` clean), no paid scoring, no `score --full`, no pushes, no writes to site drafts, Notion or Linear.

## What is in this batch

- **50 records** from `projects/` in nw-project-writers: one per Project folder that holds pulled content, plus one per Project Generator test run.
  - 37 published Projects, from `projects/<slug>/pulls/<version>/project.json`.
  - 13 unpublished Project Generator runs, from `projects/{first-gen-baseline,first-gen-79daf6f,nex-4644-gen-test}/runs/*/project.json`. Their `url` is `""`. 9 of them come from one outline ("AI Study Buddy"), so `manifest.csv` gives them the same `group` (`outline:study-buddy`). **Keep one group in one fold**, or the model is tested on near-copies of its training text.
- 3 folders have no pulled content and are left out: `make-a-site-agent-ready-with-ora`, `vorssaint-mac-basics`, `vorssaint-mac-toolkit` (research, outline and Handoff Prompt only).
- `project` is the stored `project.json` (block/v1 Version Content), unmodified. It also carries `projectVersionId`, and section `id`s, next to the five content keys.
- **Version choice.** One record per Project, so ids stay unique. A folder can hold several pulls. The export takes the version a blind human grade was made on; else the version the latest full eval score was run on; else the latest published pull. `manifest.csv` records the choice (`version_choice`, `n_versions_in_repo`), so the label always describes the exported content.
- `author_type` is `nextwork` for every record: this repo is NextWork's Project-writing workspace, so every Project in it is a NextWork Project. The API's `kind` is `learner` for most of them, because the Project Generator publishes under the writer's own account. The `kind` field alone would mislabel them as community.

## Counts

**Label rule 2026-12-05 (Don, relayed by ai570-lead t2t).** Every v1 NextWork team Project (era `legacy`, i.e. `migratedFromV1: true`, and author_type `nextwork`) gets grade **A**, source `v1-nextwork-rule`. Where a blind human grade existed, it stays in the evidence. This rule comes before the mapping below and replaces the legacy proposal for NextWork v1 Projects. `validate.py` checks both directions: every legacy nextwork record carries this label, and no other record does.

| | count |
|---|---|
| author_type = nextwork | 50 |
| era = legacy | 1 |
| era = recent | 49 |
| grade = A | 7 |
| grade = B | 10 |
| grade = C | 10 |
| grade = D | 7 |
| grade = none | 16 |
| label source = eval-full-nf-uncapped | 26 |
| label source = human-blind-grade | 7 |
| label source = none | 16 |
| label source = v1-nextwork-rule | 1 |

By era and grade:

| era | A | B | C | D | none |
|---|---|---|---|---|---|
| recent | 6 | 10 | 10 | 7 | 16 |
| legacy | 1 | 0 | 0 | 0 | 0 |

By author_type and era:

| author_type | recent | legacy |
|---|---|---|
| nextwork | 49 | 1 |
| community | 0 | 0 |

## Recent vs legacy: the rule used

**Legacy = the Project's API metadata has `migratedFromV1: true`. Everything else is recent.**

Where the repo distinguishes them:
- `eval/CLAUDE.md` (Track) and `eval/src/input/load.ts`: "A Project with one [a block hidden on High] is `legacy` (an older three-track Project, whose tags don't nest)". `report.json` records it as `run.legacy`. The viewer's tag says "An older three-track Project, scored on its High track".
- `eval/fixtures/real/sources.json` marks the 4 older three-track fixtures `multiTrack: true`. Exactly those 4 have `migratedFromV1: true` in their `meta.json` (Bedrock chatbot, CodeBuild, S3 with Terraform, Kubernetes). In projects-app, `data/nw_data_elt/seeds/legacy_project_ids.csv` lists the v1 slugs moved to v2 UUIDs (uuid5) on the 2026-09-08 migration.
- Why `migratedFromV1` decides, not eval's `run.legacy` alone: the eval flag is structural (blocks hidden on High). It also fires on brand-new Project Generator output whose track tags don't nest. 1 record(s) in this batch hit that case: `Make Your Website Ready for AI Agents` (d1dd79f5, evalInputLegacy(hiddenOnHigh=12)). That one was created 2026-12-04, so it is not "older", and it stays **recent**. `manifest.csv`'s `era_signals` lists both signals for every record.
- An edge case for Don: the human grader's note on *Do this before downloading any MCP or Skill* (`e933f851`, not in this batch) calls it "a legacy project". It was hand-written in July 2026, not migrated. By this rule it is recent. If "legacy" should also cover hand-written v2 Projects from before the Project Generator, a cutoff is needed. The candidates are `meta.outlineSessionId` present (made with the Project Generator), or `createdAt` after about 2026-09-22.

## Grade and rule fields that exist

| Source (in nw-project-writers) | Fields | Narrative flow? |
|---|---|---|
| `eval/reports/<id>/<ts>/report.json` (103 Projects, 27 with a full judged score) | `scores.overall`, `scores.groups.{technical_accuracy, narrative_flow, learner_experience}` (0-100 plus band), `scores.subGroups[]`, `scores.caps[]` (Hard fails), `results[]`: `ruleId, severity (hard/firm), group, subGroup, verdict (pass/fail/not_run/not_applicable/error), decider (check/jev/claude), judges, reasoning, locations, findings`; `run.legacy`, `run.incomplete`, `run.flags` | `groups.narrative_flow` and the NF results. NF sub-groups: **Tone** (TV-*, ST-11), **Structure and progression** (AN, TY-2, IN, S0, ST, PD, CO-3/5/12, TB-10/12/16, SM, BY, MA), **Tracks** (TR-*). About 108 NF Rules. The ones closest to CONTEXT.md's "hook, momentum, balance, payoff" are IN-1/IN-2 (hook), PD-1 (problem before solution), ST-5 (early visible win), ST-7 (at most 2 setup actions before a visible run), ST-12 (designed obstacle), ST-4 (each Step ends in a check), SM-4, MA-1..7 (payoff), TV-1 (concept before action). |
| `eval/grades/grades.jsonl` (16 blind human grades) | `band`, `groups.{TA, NF, LX}` 0-100, `overall`, `tier` (excellent/typical/weak), `note`, `blind`, `inputHash` | `groups.narrative_flow`, a person's whole-Project NF judgment. **Not eval output.** |
| `eval/labels/*.jsonl` (41 unit labels) | per Criterion and unit: `verdict`, `reason`, `blind` | NF ones: `st-early-visible-win` (ST-5), `st-visible-delta-cadence`, `st-designed-obstacle` (ST-12), `sm-teasers-name-challenge` (SM-4), `pd-problem-before-solution` (PD-1). They cover fixtures only, mostly legacy, so they are per-Rule evidence, not whole-Project grades. |
| `eval/feedback/*.jsonl` (3 Projects) | Author Feedback per Rule: `decision` (e.g. `check_issue`), `note` | Mostly false-positive notes on TA/LX Checks. Not used for labels. |
| `eval/rule-runs/` | `score --rule` measurement runs | Not a Project's score (subset of Rules). Not used. |
| `eval/calibration/state.json` | per-Criterion agreement | Empty (`criteria: []`). |

Two facts limit the eval output as a label:
1. **The capped NF score is saturated.** Every one of the 27 full scores has NF = 49 or lower. A Hard fail caps a group at 49 (`eval/src/scoring.ts`, `HARD_FAIL_CAP`). PD-1 fails in 26 of 27, ST-7 in 20, and ST-12 in 19. The capped score cannot separate A from D, so the mapping below uses the **uncapped** NF pass rate: pass / (pass + fail) over the NF Rules, the same rate `scoring.ts` computes before the cap.
2. **The free checks-only mode does not measure narrative flow.** It decides 20 to 35 of the ~108 NF Rules (depending on the Project), all structural (anatomy, order, Step 0, Secret Mission shape, tracks). On the 12 distinct recent Project versions that also have a blind human grade, its NF pass rate correlates **negatively** with the human NF score (Spearman rho = -0.38). I ran it on every record, in process and with no judge, and wrote nothing to the repo. Its value is in `manifest.csv` (`checks_only_nf_uncapped`, `checks_only_nf_fails`) as a feature, but **it is not mapped to a label**.

## Proposed mapping to A-D (recent only), for Don to approve

Apply in order. The first source that exists for the exported content hash gives the label.

1. **Blind human grade** (`source: human-blind-grade`). This is not eval output, so it may label legacy Projects too. It uses the grade's `groups.narrative_flow`: **A >= 85, B 78-84, C 70-77, D < 70**. On the 16 grades this gives A 3, B 7, C 5, D 1, close to the human tiers (excellent/typical/weak).
2. **Full eval score** (`source: eval-full-nf-uncapped`), **recent only**, from the latest judged `report.json` on the same content hash with at most 2 NF errors. It uses the uncapped NF pass rate: **A >= 78, B 72-77.9, C 66-71.9, D < 66**. The cut points are near the quartiles of the 27 full scores (57.7 to 82.9, median about 70.5). **Caveat:** this is unvalidated. Only one Project has both a human grade and a full score (*Build a Custom Agent Harness*: human NF 92 = A, eval uncapped 67.6 = C), and they disagree. Treat these labels as weak until a few more full-scored Projects get blind grades (`npm run grade`, free).
3. Otherwise `label: null`. The checks-only rate is not used (see above).

Options I did not apply: a one-tier downgrade at 6 or more NF Hard fails. It would move 3 records down. Because PD-1/ST-7/ST-12 fail almost everywhere, it adds judge noise more than signal.

## Proposal for legacy Projects

*Superseded for NextWork v1 Projects by the label rule of 2026-12-05 (see Counts). Kept for any community legacy Projects and as background.*

Their eval grades are **never** mapped (enforced: `validate.py` fails any legacy record with an `eval*` label source). This batch has only one legacy record (*AI Finance Agent with Amazon Bedrock*). Under the 2026-12-05 rule its label is A (`v1-nextwork-rule`). Proposed, in order of trust:

1. **Human blind grades.** Four legacy fixtures already have them (Bedrock chatbot NF 80 = B, S3 with Terraform 76 = C, CodeBuild 74 = C, Kubernetes 74 = C). They label those Projects wherever the exported content hash matches. Don could grade 15-20 more legacy Projects with `npm run grade` (free, about 5 minutes each) to give the legacy era its own small gold set.
2. **Legacy originals as well-formed sources for corruption labels.** Treat each legacy original as an uncorrupted source, with no absolute grade. Then derive C/D examples by controlled corruption (shuffle Steps, drop the Intro or Mission Accomplished, splice in a Step from another Project). That is Farag et al. (2018) as in the plan. Labels are relative to the source ("original" vs "1 or 2 damage levels"). Keep each original and its corruptions in one fold.
3. **Outcome signal as a feature, not a label.** `completions` from the public catalogue (batch 2 `manifest.csv`) shows a legacy Project worked for learners ("popular legacy project" in the grader's notes). Use it as a covariate or tie-breaker. Do not use it as a narrative-flow grade.

Not recommended: re-scoring legacy Projects on a subset of eval Rules. The cut would itself be a judgment about which Rules are "old patterns", and the checks-only subset already disagrees with people.

## Five sample projects for Don to read

### Build a Custom Agent Harness

- id: `fbd360ae-3944-42e5-8cc2-2a8a8d6a55b8`
- url: https://nextwork.ai/projects/fbd360ae-3944-42e5-8cc2-2a8a8d6a55b8
- version: v35, era: recent, author_type: nextwork
- label: **A** (human-blind-grade)
- evidence: Blind human grade 2026-10-29 (eval/grades/grades.jsonl), same content hash: narrative_flow 92/100, overall 86, tier excellent. Note: "Learners enjoyed it, main knock was that it was very dense". Thresholds A>=85, B>=78, C>=70, else D.

### Build a PARA Project Command Center

- id: `51f3ac74-2bfc-4668-bf6f-c80b0afaa150`
- url: https://nextwork.ai/projects/51f3ac74-2bfc-4668-bf6f-c80b0afaa150
- version: v9, era: recent, author_type: nextwork
- label: **D** (human-blind-grade)
- evidence: Blind human grade 2026-10-29 (eval/grades/grades.jsonl), same content hash: narrative_flow 66/100, overall 62, tier weak. Thresholds A>=85, B>=78, C>=70, else D.

### Track Sales Targets with Claude in Excel

- id: `c8f65b5f-0bf9-4aa9-a84a-7da6bfb5c470`
- url: https://nextwork.ai/projects/c8f65b5f-0bf9-4aa9-a84a-7da6bfb5c470
- version: v5, era: recent, author_type: nextwork
- label: **A** (eval-full-nf-uncapped)
- evidence: eval full score 2026-11-28 (eval/reports/c8f65b5f-0bf9-4aa9-a84a-7da6bfb5c470/2026-11-28T01-23-37-202Z/report.json), same content hash: Narrative Flow uncapped pass rate 79.6% (74 pass / 19 fail of NF Rules; capped NF 49). NF Hard fails: PD-1. Thresholds A>=78, B>=72, C>=66, else D. Not yet validated against human grades.

### Use Linear and GitHub to Ship AI Fixes

- id: `526c4380-2b6d-4a0e-ae72-0aa18af3388c`
- url: https://nextwork.ai/projects/526c4380-2b6d-4a0e-ae72-0aa18af3388c
- version: v10, era: recent, author_type: nextwork
- label: **D** (eval-full-nf-uncapped)
- evidence: eval full score 2026-11-03 (eval/reports/526c4380-2b6d-4a0e-ae72-0aa18af3388c/2026-11-03T20-07-12-949Z/report.json), same content hash: Narrative Flow uncapped pass rate 60.6% (43 pass / 28 fail of NF Rules; capped NF 49). NF Hard fails: IN-2, PD-1, PD-3, PD-6, ST-12, ST-4, ST-5, ST-6, ST-7, TV-1. Thresholds A>=78, B>=72, C>=66, else D. Not yet validated against human grades.

### AI Finance Agent with Amazon Bedrock

- id: `0e774b8e-2692-5649-a933-487afa1742ab`
- url: https://nextwork.ai/projects/0e774b8e-2692-5649-a933-487afa1742ab
- version: v1, era: legacy, author_type: nextwork
- label: **A** (v1-nextwork-rule)
- evidence: v1 NextWork project (migratedFromV1: true); Don's rule 2026-12-05: v1 NextWork team projects are grade A.

## Validation

Run: `python3 /Users/don/ai570-export/validate.py` (checks every batch present).

- `/Users/don/ai570-export/batch-01/projects.jsonl`: 50 lines
- Checks: every line parses as JSON; keys `id`, `title`, `url`, `version`, `author_type`, `era`, `project`, `label` present; `project` has intro, steps (list), secretMission, missionAccomplished; author_type and era in their enums; a label has grade A-D, source and evidence; no legacy record carries an eval-sourced label; ids unique across all batch files.
- Result: **PASS**, 0 problems

## Files

- `projects.jsonl`: the records (spec format).
- `manifest.csv`: one row per record with the repo path, versionId, version choice, `group`, era signals, label source, human NF, eval-full uncapped NF and its report path, checks-only NF rate and fails, content hash, and completeness counts.
- `../validate.py`: the validation check across all batches.
- `../_work/`: the scripts that made this batch (`build_b1.py`, `lib.py`, `checks_only.mjs`, `agg_reports.py`) and their intermediate files.
