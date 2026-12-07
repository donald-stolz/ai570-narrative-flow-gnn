# AI-570 export, batch-10: community Projects from the public activity feed

Generated 2026-12-05 by the `ai570-community` agent (herdr t15s), lead `ai570-lead` (don-pc/t2t). Read-only: plain unauthenticated GETs on public nextwork.ai endpoints, no login, no admin API, no paid scoring, no pushes or commits, no writes to the website, Site Drafts, Notion or Linear. Nothing was written in nw-project-writers.

## Route to community Projects

The public catalogue (`/api/v1/explore/catalogue`, batch-02) lists only 2 community Projects, but `GET /api/v1/explore/stats` reports `publishedProjects: 8450`. The site's own JS bundles name a public activity feed, which lists learners' Projects:

1. `GET https://nextwork.ai/api/v1/activity/feed?limit=50&cursor=<nextCursor>`: public, no auth. Items are `completed` or `generated` events with a `projectId` and the owner's public nickname. Paged to the end: **333 pages**, 2026-12-05 back to 2026-06-26. Raw pages: `../_work/c_feed/`.
2. Every `projectId` not in the public catalogue: `GET /api/v1/projects/<id>` (metadata) and, when `visibility: public` and `kind` is not `nextwork`, `GET /api/v1/projects/<id>/versions/<currentVersionId>/content` (Version Content, stored unmodified as `project`). Paced at 1 request per second, at most 2 in parallel. Raw files: `../_work/c_raw/<id>/`.
3. Fetching stopped once the pool passed 400 (lead's instruction): 418 Projects fetched of about 4,400 feed candidates. The rest of the feed and the public sitemap (8,258 ids beyond the catalogue, `../_work/b4_probe/`) are untouched and available for more batches.

Other routes found and not used: `/api/v1/portfolios/<nickname>/work` (public, a user's work list), `/api/v1/explore/trending` and `/explore/home` (public, mostly NextWork Projects), `/api/v1/admin/projects` (401 without login; skipped as the lead asked).

## Selection

1. **Author rule:** `community` = `kind: learner` and the owner is not a staff account. Staff accounts = the 8 owners of Projects in nw-project-writers (batch-02's rule) plus every owner of a `kind: nextwork` Project in the public catalogue (NextWork staff who publish official Projects, such as `rita`, `itsamberwinton`, `krishna`). Owner ids and nicknames are not exported in the records.
2. **Dedupe:** ids in any other `batch-*/projects.jsonl` are dropped; same owner and same normalised title (a regenerated copy) keeps only the most complete; identical eval content hash keeps one.
3. **Complete:** all four required parts substantive (Intro >= 3 blocks, >= 3 Steps with >= 3 blocks, Secret Mission >= 3 blocks, Mission Accomplished >= 2 blocks), and eval's input schema accepts it (free checks-only run, in process).
4. **Rank** by batch-02's completeness key (parts, Before You Go, non-empty Steps capped at 12, total blocks). batch-10 = ranks 1-100, batch-11 = ranks 101-200.

Exclusions across the fetched set: already in batch-04: 57, staff owner: 29, already in batch-01: 3, same owner + title as a chosen Project: 1. Eligible after dedupe: 328; 128 complete community Projects are left over for a later batch.

## Counts

| | count |
|---|---|
| records | 100 |
| author_type = community | 100 |
| era = recent | 100 |
| era = legacy | 0 |
| label = null | 100 |
| has Before You Go | 100 |
| made with the Project Generator (`outlineSessionId`) | 92 |
| seen as a `generated` event in the feed | 93 |
| distinct owners | 68 |

Non-empty Steps 6-13; total blocks 280-1269. Difficulty: medium 69, hard 18, easy 13. Created 2026-05-04 to 2026-12-04. Versions: v1 59, v2 22, v3 7, v4 6, v5 3, v13 1.

Top categories: Java Backend Development (4); AI Engineering (4); Secure Linux Infrastructure (3); Azure CI/CD for DevSecOps (2); Data Science (2); Solutions Engineering (2); 7 Day DevOps Challenge (2); AWS Cloud Security (2); Laravel (2); Agent Token Exchange (2).

## Era and labels

- **Era** from `migratedFromV1` in the API metadata, as batch-02. No community Project here is migrated, so all are `recent`. eval's structural `legacy` signal is in `manifest.csv` `era_signals` but does not decide.
- **Labels:** all `null`. No record has a blind human grade (`eval/grades/grades.jsonl`) or a full eval score on its content hash, and batch-02's mapping does not map free checks-only values. Checks-only NF values are in `manifest.csv` as features only. The v1-nextwork-rule does not apply (community).

## Owner concentration (flag, not capped)

Per the lead, owners are not capped. Projects per owner in this batch: `williswelcome` 9, `baba-oluk` 5, `sincere_chartreuse_zealous_fairy` 4, `natasha_ong` 3, `optimistic_gold_timid_pufferfish` 3, `blissful_lavender_zesty_panda` 3.
Across batch-10 and batch-11 together: `williswelcome` 16, `natasha_ong` 10, `blissful_lavender_zesty_panda` 8, `baba-oluk` 6, `vibrant_azure_daring_bear` 5 of 200. **`natasha_ong` has 10**; `williswelcome` has 16. A fold split for training should group by owner. Owner nicknames per id are in `../_work/c_raw/<id>/meta.json`, not in the records.

## Staff-owned Projects excluded (handed to ai570-pull)

86 staff-owned public Projects were found in the feed. None are in this batch. Each is one line `{id, meta, raw_dir}` in `../_work/staff_ids.jsonl` for ai570-pull (t15m): the first 57 are already exported as NextWork records in `batch-04`; the other 29 were found later and are not in any batch yet.

| id | owner | title | in batch-04 |
|---|---|---|---|
| `00ea6df2-d825-4226-b39d-f5c8093f389c` | maximussoares | Spot Patterns in Your Health Data | yes |
| `01efea64-1d8c-4d0f-9a0c-1b99b44c6981` | rita | Create a Pre-Launch Marketing Plan | yes |
| `0cd7a766-879f-4483-a093-f87709d2ffe7` | illusionmenon | Build a Viral X Account with Grok Bot | yes |
| `0ed93c24-7aba-4a5a-9b5a-cd2c21e4223e` | rita | Validate a Business Idea with Claude | yes |
| `1c022d1a-24e8-4e68-8eab-0cc3cfb04f40` | builtwithroy | Build a Full-Stack Repo Template | yes |
| `204c41c7-0373-43aa-ab74-e50d61e989d7` | maximussoares | VPC with Public and Private Subnets | yes |
| `20cabb08-0dc2-4afe-ac07-b2afd43085b3` | nyx | Automate Customer Support Triage | yes |
| `24cebe35-5e8e-4a0b-b437-4bedf700432a` | zealous_indigo_proud_mangrove_apple | Set Up Your AI Agent Team on Bitts | yes |
| `31c0c803-f85c-4572-88d1-7731a5e32bc8` | maximussoares | Build a First/Then Board | yes |
| `32295bd2-aa67-48fa-920d-48286e37b6b8` | itsamberwinton | Grandma's First ChatGPT Poster | yes |
| `3458b806-2a1e-48bc-938d-0179910669d3` | rita | Research Industry Opportunities | yes |
| `37a4ef2d-3954-4639-afb7-5a2dc64ea1ed` | illusionmenon | Find Verified Jobs with Firecrawl | yes |
| `4174a2a2-390e-48ff-960e-44751e9d63f7` | maximussoares | Touch Grass Without Going Outside | yes |
| `422bb614-b20d-4567-8c93-612df4c73f3a` | itsamberwinton | Newspaper Portfolio with Claude | yes |
| `483140db-7b79-42a4-afd9-40e3d6760784` | maximussoares | Shrink Mac Screenshots with Clop | yes |
| `4e076b72-9eaa-493b-849d-0f353a434cca` | rita | Build a Monthly P&L Dashboard | yes |
| `5179801e-b9f8-4278-bb02-8f396de2fb08` | maximussoares | Build a Camera That Pauses Your TV | yes |
| `5e6fd61f-084c-41de-b7dd-cdaefd0184ef` | loheth | Make Your SSH Quantum-Safe with Python | yes |
| `5e748a5c-1510-4280-ad87-46a7a7e4565f` | rita | Build Tech Briefings with Claude Code | yes |
| `5fdeb6e6-f012-486e-94ea-94ad35676c19` | maximussoares | Build a GolfDB Cohort Builder | yes |
| `6009bfd9-a305-4e75-833a-a706ecdac88e` | maximussoares | Build a Webcam Face-Touch Alarm | yes |
| `603be8bc-e361-4a17-9650-30f202680c81` | maximussoares | Turn Your Body Into a Game Controller | yes |
| `65778a24-79c2-4d10-a327-9bbe15d1ec35` | maximussoares | Check If Your Panel Can Charge an EV | yes |
| `68048c12-cc05-4d72-8f51-2588fd43740e` | maximussoares | Control a Robot Arm From Anywhere | yes |
| `697fc133-ec40-4e30-bbd9-aea46d0980b6` | maximussoares | Build an AI Coach for Your Swing | yes |
| `730787e3-bd8a-4a00-b05a-bc341b085359` | illusionmenon | Turn Research Into Original Social Posts | yes |
| `7690a473-f671-408f-bc04-743250a5ae10` | klaus | Run Warp Agents with Git Worktrees | yes |
| `7790adb1-14e6-45ec-8ced-dff06c228f28` | nyx | Build a Lead-Rescue Automation in n8n | yes |
| `7c508183-8022-42c7-8fc4-0abdb04ace05` | don | Build a Herdr Review Loop | yes |
| `80c3443d-11ba-4090-b10d-ce9fc77a0b8d` | builtwithroy | Bedrock Least-Privilege Model Decision | yes |
| `8807b420-8016-4010-b124-6fa03eeb5af6` | loheth | Catch Forms That Spy on You with Python | yes |
| `8f1f19a1-cca1-454b-a1d9-eac9a9781252` | maximussoares | Build a Bird Cam That Names Every Bird | yes |
| `94178e79-9f1e-43c7-be05-364c3e52b3ab` | loheth | Cut AI Costs with Model2Vec | yes |
| `9692636e-a2af-4106-9dfa-a00f15f21fc5` | klaus | Design AWS to GCP Migration with Floci | yes |
| `9bb23b04-0019-4ea7-9ffe-45d3cd07e26b` | maximussoares | Find the Videos Hacker News Loves | yes |
| `a2eafa1c-e6af-42cb-9f09-2cd05725076c` | maximussoares | Build a Crowdsourced Rent Map | yes |
| `a7756053-0925-4139-8a83-0c0ac07c74b7` | maximussoares | Build a 3D Smart Home with Claude Code | yes |
| `a802b71c-a292-4d4a-8c89-7c12932e2627` | maximussoares | Find What's Filling Your Computer | yes |
| `a976392c-7469-4f3f-8262-2f1f0b0527bc` | loheth | Build a Persistent FastAPI Task API | yes |
| `a9ade19c-b57d-4371-9ed2-aba4e7760aa0` | krishna | Compare OpenRouter Model Providers | yes |
| `b09b570c-66f9-417b-b446-b35b7f387087` | jamalgross | Map Relationships with Gephi Lite | yes |
| `b4b01df5-37b6-4e90-aa9c-e76926ebd158` | maximussoares | Build a 3D Portfolio Site | yes |
| `b6af9147-e75c-4afe-a3eb-2f6ea72f8584` | loheth | Find Quantum-Ready Sites with Python | yes |
| `b964cdc8-548a-46da-957b-038658f2547e` | jamalgross | Build Workflow X-Ray | yes |
| `bafd469e-b57a-4518-ae00-3f9ef842aea0` | itsamberwinton | Your First Safe AI Conversation | yes |
| `bdbb4022-6ee3-4c2c-a0f3-890ad8262e38` | builtwithroy | AWS Catalog Reconciler | yes |
| `be93f137-1082-46d8-b5ac-f6c7dcf54bac` | klaus | Build a Focus Island with Vorssaint | yes |
| `c8125c28-7bd4-4555-aa69-e3cc5e9c69d7` | rita | Plan an Instagram Launch | yes |
| `ca2fef79-193f-4504-a741-f0c6c682b878` | rita | Build a Career Event Curator | yes |
| `cdb62e87-8ee5-431c-b89e-62601571b832` | rita | Build a Personal Internship OS in Claude | yes |
| `d178d8b6-9cb7-4d06-bb91-81b10e26d95b` | rita | Plan a Physical Product Launch | yes |
| `d3374648-ab6f-4d97-902e-b5cd87c157cb` | maximussoares | Build Your Own Arduino Lessons Site | yes |
| `e9685e6c-01bf-4e45-b432-3eb71777ce9c` | rita | Automate Tech Briefings with Claude | yes |
| `ea97cb58-0718-46c4-af7d-c90c9618dcc0` | maximussoares | Make a Game Mission with Claude Code | yes |
| `ed633ad0-8254-45c9-bc16-8cac6deae546` | loheth | Size Up Amazon Ergo with Python | yes |
| `f6fe7686-7d20-4c9e-9859-c7afe9b47e6f` | itsamberwinton | Build a Linux Command-Line Practice Lab | yes |
| `fcdcb451-47a1-4464-bf78-aee8ba5dc56e` | illusionmenon | Map AI Literacy Evidence | yes |
| `048b545e-e8fe-4e69-8612-f19059d0964c` | maximussoares | Balance a Machine in Simulation | no |
| `069c3528-b55c-43ca-aa0e-bd606fa4d44a` | brandon | Build a Codex Visual Deck Skill | no |
| `11e85cb6-0bdc-48e0-966e-cdadba7f3740` | maximussoares | Build a 3D Heart X-ray Viewer | no |
| `17aca6a8-803e-43bb-9e3f-b1ca0b779f29` | maximussoares | Build a Vehicle Telemetry Decoder | no |
| `1bf2f403-bbb7-40d6-be6b-b2f7ec884e62` | maximussoares | Locate Your Video With Plane Sounds | no |
| `30fb5f47-20c1-4e7b-a682-d762d6153fa3` | maximussoares | Build Live Car Gauges with OBD2 | no |
| `35a8cb1d-25a6-4913-aa82-63a7e416063d` | maximussoares | Build a Family TV Home Screen | no |
| `3cea0b28-e4a4-4530-ad50-d92d595d4b73` | maximussoares | Revive an Old Printer with Claude Code | no |
| `3e1d86f2-bc35-4e57-9a60-a1f78be64a01` | maximussoares | Build a Smart Mirror Dashboard | no |
| `491a790a-cae6-4d4e-8aec-7230c1c19278` | builtwithroy | Call Summaries on the Record | no |
| `4c39b7bc-f4ae-4120-8ad2-8d5424695cd8` | builtwithroy | Build the Gate That Says No | no |
| `51485076-3b89-43af-8baf-45833d23370a` | rita | Build an Internship Tracker in Notion | no |
| `61411fde-d4db-483e-b009-49f1498c0dac` | maximussoares | Explore a Cancer Protein with AlphaFold | no |
| `62bf8f55-4043-454b-bc72-c913015ad088` | loheth | Make a Web App Survive on Kubernetes | no |
| `70652ee7-e1f3-4d2d-ab83-e61be9b20272` | maximussoares | Build a Car Dashboard on an iPad | no |
| `75892e9a-b5d8-4417-97fe-d78fb463ffcd` | triscravello | Design a Reliable AI Support Assistant | no |
| `76ed1ed2-ac51-443e-9969-777170049999` | maximussoares | Run an AI Weather Forecast Yourself | no |
| `8c7541cc-6feb-467d-8a18-283a5214415a` | triscravello | Build Neon Dispatch | no |
| `8d693525-3983-4905-9b11-8b175d0931d5` | jamalgross | Build a Multi-Agent Gift Finder | no |
| `9b2aa04e-33d2-440c-8559-c222d0bff11f` | illusionmenon | Tailor a Resume to Any Job with Claude | no |
| `9c571413-827a-4a5a-af33-64c8e6a59d3d` | maximussoares | Build an AI Co-Scientist in Claude Code | no |
| `9e06fde9-0c33-427a-a1fb-3ce919df1050` | maximussoares | Build and Inspect an MCP Demo | no |
| `c4ff00b6-1ea9-4f78-883c-d7ef19d46983` | maximussoares | Build a Bluetooth Heart Rate Chart | no |
| `cee161d1-583a-4488-afa5-00f1cf615992` | loheth | Build a CSV Expense Tracker CLI | no |
| `cef2b0fc-776b-4069-9d33-fab122ad535c` | jamalgross | Build a Career Story Vault | no |
| `d781fa63-de60-45be-897e-d72d66cca90f` | maximussoares | Auto-DM Instagram Comments | no |
| `e6bc4982-f871-40ad-93cd-f37d92b03053` | maximussoares | Build Your Own Running Heatmap | no |
| `e83c876f-68ab-4382-9630-4ecfb8b53e78` | don | Race Claude Code vs Codex with Vorssaint | no |
| `eeab9331-cdd6-4b97-9a55-07a738b528c3` | maximussoares | Map Power-Plant Emitters with Claude | no |

## Sample Projects

- **Part 2: Deploy with Azure Pipelines**: https://nextwork.ai/projects/6a286ce1-89bc-4409-96ce-b3cdf12f0c9e (v13, 13 Steps, 527 blocks, Azure CI/CD for DevSecOps, medium)
- **Break and Recover a Three-Server Network**: https://nextwork.ai/projects/76f731bf-11b9-4565-a019-1e5d8dd35768 (v2, 11 Steps, 1269 blocks, Secure Linux Infrastructure, hard)
- **Ship an Appointment AI Copilot**: https://nextwork.ai/projects/1af43cb8-9ab7-469a-9fbd-cd4700c2ec20 (v1, 10 Steps, 883 blocks, Applied AI Engineering, hard)
- **Duplicate-Safe Inventory Checkout**: https://nextwork.ai/projects/077a0a76-30fb-4c5c-a378-3e74afc8b1b2 (v2, 6 Steps, 534 blocks, Full-Stack Development, easy)
- **Build a Local AI Workflow in Python**: https://nextwork.ai/projects/6ef20acd-3ca8-4a43-a6bf-9f04adba6d65 (v2, 6 Steps, 530 blocks, Python for AI, easy)

## Validation

Run: `python3 /Users/don/ai570-export/validate.py` (every batch present).

```
/Users/don/ai570-export/batch-01/projects.jsonl: 50 lines
/Users/don/ai570-export/batch-02/projects.jsonl: 100 lines
/Users/don/ai570-export/batch-03/projects.jsonl: 43 lines
/Users/don/ai570-export/batch-04/projects.jsonl: 57 lines
/Users/don/ai570-export/batch-10/projects.jsonl: 100 lines
/Users/don/ai570-export/batch-11/projects.jsonl: 100 lines
total 450 records, 0 problems
```

## Files

- `projects.jsonl`: the records (batch-02 format, `author_type: community`, `label: null`).
- `manifest.csv`: batch-02's columns. `author_rule` also gives the feed event counts; `completions` is empty (not in the feed metadata).
- `../_work/`: `feed_c.py` (feed pages), `fetch_c.py` (metadata + content), `checks_c.sh` (free checks-only), `build_c.py` (selection, both batches), `write_report_c.py`, `c_summary.json`, `c_state.json` (404s), `staff_ids.jsonl`.
