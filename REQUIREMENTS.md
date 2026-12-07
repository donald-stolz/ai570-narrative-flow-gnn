# AI 570 Final Project: Requirements

Collected from Canvas (course 2480724) on 2026-12-02. The source pages are saved as PDFs in `canvas/`.
Team 10 (Donald Stolz, Storm Stokes): *Graph Neural Network Evaluator for Narrative Flow* (proposal: `../Deep Learning Project Proposal.pdf`).

## Due dates (all 11:59 PM Eastern)

| Due | What | Where | Weight |
|---|---|---|---|
| **Sun Dec 6** | Post the team's video presentation | Project Presentation (Video) discussion | 10% |
| **Fri Dec 11** | Give individual feedback on Team 11's presentation (or Team 1's, if Team 10 is the last team) | same discussion | part of the presentation grade |
| **Fri Dec 11** | Submit the final deliverables as one zip | Final Project Deliverables assignment (group submission; upload or URL) | 30% |
| **Fri Dec 11** | Submit the peer evaluation form (individual) | Peer Evaluation Form for Group Project assignment | 0 pts |

The deliverables deadline is **firm**: the assignment locks at the due time, and the assignment page says late submissions won't count. The syllabus's general late policy (7 days at 10% per day) does not apply here.
The project as a whole is 50% of the course grade: proposal 10% (done), deliverables 30%, presentation 10%. No rubric is attached to any project item on Canvas. The L14 page says "The project grade will take the oral presentation into consideration."

## 1. Final deliverables zip

Zip name: `Donald Stolz-Storm Stokes-DL project.zip` (template: `[Firstname Lastname1]-[Firstname Lastname2]-DL project.zip`).

Contents:

1. **Source code**: `Donald Stolz-Storm Stokes-Code.zip`
   - Jupyter notebook **with output cells** (or a PyCharm project)
   - Template: *Deep Learning - Template- Code.ipynb* (a PDF version is also on Canvas)
   - **Saved model with weights and biases**
2. **Slides**: `Donald Stolz-Storm Stokes-slides.ppt(x)`
   - Template: *Deep Learning - Template for Slides.pptx*
3. **Report**: `Donald Stolz-Storm Stokes-report.doc(x)` (MS Word)
   - Template: *Deep Learning - Template - Project Write up.docx*
   - Length: the sources disagree (see below). Aim for **10+ pages of body**, excluding the title page, to satisfy all of them.
   - Covers the project objectives, the predictive analytics methodology, and the major outcomes and evaluation
   - Includes the project title, the team members, the problem description, the dataset description and source, and a short description of what the code does
   - Includes **an individual feedback page** on lessons learned, difficulties, and collaboration with your teammate
   - Extra pages for title, team list, references, and appendix are allowed
4. **Dataset**: `Donald Stolz-Storm Stokes-dataset.zip`
   - The data files needed to re-run and evaluate the project
   - If the data is too large, include a SharePoint/OneDrive download link instead
5. **Readme.txt** (about half a page)
   - Short abstract
   - Team members
   - How to run the code, including any command lines and arguments
   - The readme and code may be put on GitLab for your CV

Also note:
- Every submission is checked by **Turnitin**.
- Cite your dataset sources and explain any reused code.
- Deliverables may be used by Penn State for teaching.

### Report length: what each source says

- L14 page 14.1: 6–8 pages
- Final Project Deliverables assignment: about 8 pages on average
- Project Guidelines: "10+ pages", and "at least 8 pages, including input from the technical survey"
- Syllabus: "10+ pages excluding the title page"

## 2. Video presentation (due Dec 6)

- About **25 minutes**, recorded on Zoom or Kaltura.
- **Both teammates present**, and the video **includes a demonstration**. It should cover all the points in the write-up.
- One team member posts it to the *Project Presentation (Video)* discussion:
  - Title the post: `Team 10: <Project Title> (Donald Stolz - Storm Stokes)`
  - The post body has a summary of the project (5 or more sentences) plus the video
  - The video goes in as a OneDrive link with view permission set, or as an embedded Kaltura video
- The video also goes to the instructor's shared folder along with the deliverables.
- Reply to the peer-evaluation posts on your own video.
- Examples from past teams are on the *Examples of Deep Learning Video Presentations* page.

## 3. Peer feedback (due Dec 11, individual)

- Team N evaluates Team N+1, so Team 10 evaluates **Team 11**, or **Team 1** if Team 10 is the last team. Check the team count on the discussion.
- **Each member posts separately**: 3 strengths, 3 issues to improve, and optionally questions about the project and its results.

## 4. Peer Evaluation Form (due Dec 11, individual)

Fill in and upload the *Peer Evaluation Form for Group Project.docx* (Canvas file 191609163). It rates how well you worked with your teammate. A blank copy of the earlier version is at `../Early Peer Evaluation Form for Group Project.docx`.

## Clarified with Don (2026-12-04)

| Question | Don's answer | What it changes |
|---|---|---|
| Where is the dataset? | Not pulled yet. It comes from NW-MBP, which has read-only DB access, with the tooling in the `nw-project-writers` repo. | Data pull is the first step of the build, run on `nw-mbp`. |
| Who presents? | Both teammates. | The video has two presenters, as Canvas requires. |
| What does this run cover? | Code + Readme.txt. | Report, slides and video are later runs; they read `RESULTS.md`. |
| Code template? | Retry Chrome. | Downloaded 2026-12-04 to `canvas/Deep Learning - Template- Code.ipynb`; the notebook follows its section order. |
| Where do A–D labels come from? | Some projects are already graded and easy to label. The rules and eval system in `nw-project-writers` lay the foundation. The rest will likely be "weak" labels, 100% automated. | Each label carries its source (graded / automated). The notebook and Readme disclose the weak labels. |
| What may leave NextWork in the dataset zip? | Everything pulled. | Raw project JSON goes in the dataset zip. |
| Stack? | Keras + own GCN layer. | Custom Keras graph layers, `.keras` saved model, frozen pretrained sentence encoder for node features. |
| How many projects, which pool? | ~400, mix of NextWork and community. Start with the projects already graded in the local repo. Pull in batches so Don reviews samples of each batch. | Batch 1 = graded projects in the repo; every later batch waits for Don's sample review. |
| Baselines? | TF-IDF + logistic regression, mean-pool MLP, GRU over the section sequence. | Three baselines against the GNN. |
| If the GNN misses 85% or a baseline wins? | Report as measured, and also run A/B vs C/D (pass/flag) as a secondary task. | Second task in the notebook; no tuning to a target. |
| Demo? | A notebook demo cell. | Final notebook section: load saved model, one project in, graph drawn, grade and probabilities out. |
| Graph design? | Section nodes; sequence, intro↔conclusion and semantic-similarity edges. | Fixed in PLAN.md. |

## Not yet saved locally

Still on Canvas (not needed for the code run):

- Deep Learning - Template for Slides.pptx
- Deep Learning - Template - Project Write up.docx
- Peer Evaluation Form for Group Project.docx
