# AI 570 final project video: demo walkthrough (slide S23)

Final, 2026-12-06. Target 3:20. Written from the notebook's demo cell
(`parts/notebook/md/09_demo.py`) and the executed run. The values below are from
`brief/RESULTS.md` (Demo section). The saved model is the GAT, so the demo reads attention
weights. If the screen shows different values from the ones below, read what is on screen.

## What the demo cell does today

Read from the code, so the walkthrough matches it:

- `DEMO_JSON = None` grades one project of the test set, picked by `DEMO_INDEX` (an index into
  `test_idx`, default 0). Its embedding is already cached, so the cell runs in seconds, and the
  output shows the true label. `DEMO_INDEX` is ignored when `DEMO_JSON` is set.
- `DEMO_JSON = "path/to/project.json"` grades any NextWork content JSON. The project gets a fresh
  id, so it is embedded live with sentence-transformers. The true label prints as `None`.
- It loads `narrative_flow_gnn.keras` and `narrative_flow_gnn_config.json`, builds the graph with
  the saved edge setting and threshold, applies the saved count scaling, and predicts.
- It prints the project title, `Predicted grade: X   (true label: Y)`, and four lines
  `P(A) = 0.xxx ####` with a text bar.
- It draws the section graph as an arc diagram: sections left to right, sequence edges solid
  grey, every other edge a dashed orange arc.
- Node colour and size show the attention each section receives, averaged over heads and summed
  over senders, with a colour bar labelled "Node weight". The saved model is the GAT (the config
  says `"model": "GAT"`), so nothing extra is printed. This is an indication of which sections
  the model weighted, not an exact attribution.
- The demo cell needs the cells above it to have run (the graph layers, `load_dataset`, `raw`,
  `test_idx` are defined there). It does not run in a fresh kernel on its own.

## Before recording

1. On don-pc (the notebook, the course venv and the GPU are there; the demo is recorded on that
   machine), in `/home/don/PSU/AI-570/Final Project`, open the executed notebook
   `Donald Stolz-Storm Stokes-Code.ipynb` in JupyterLab and run all cells once on the real data.
   Wait for the last cell. Confirm there are no error cells.
2. Confirm `narrative_flow_gnn.keras` and `narrative_flow_gnn_config.json` sit next to the notebook.
3. Open `narrative_flow_gnn_config.json` and confirm it says `"model": "GAT"` and a similarity
   threshold of 0.6.
4. Set `DEMO_JSON = None` and `DEMO_INDEX = 0` and run the demo cell once. It should print
   *AI Finance Agent with Amazon Bedrock*, true label A, predicted A. Find that project's public
   page on nextwork.ai and keep it open in a second browser tab. If it has no public page, skip
   step 3 of the walkthrough. Do not change `DEMO_INDEX`: the values in this file and on the
   slides are for index 0.
5. Confirm `DEMO_JSON = None` and `DEMO_INDEX = 0`. Clear the demo
   cell's output so the run on camera is real.
6. Browser zoom 125 to 150 percent. Hide the file browser sidebar after step 1. Close other tabs
   and notifications. Share only the browser window.
7. Scroll the notebook to the top.

## Walkthrough

Times are cumulative. The spoken lines are a draft in Don's voice; say them in your own words.

### 1. The folder (0:00 to 0:20)

- **Do:** Show the JupyterLab file browser. Point at the notebook, `narrative_flow_gnn.keras`,
  `narrative_flow_gnn_config.json`, and the `data/` folder.
- **Say:** "This is what the code zip and the dataset zip unpack to. One notebook, the saved
  model with its weights, a small config file that records which model was saved and how its
  graph was built, and the data folder with the projects and the cached embeddings."

### 2. The notebook (0:20 to 0:40)

- **Do:** Click into the notebook. Open the table of contents panel, or scroll slowly past the
  section headings: Problem Statement, Data Collection, Data Preprocessing, Methodology, Model
  Fitting and Validation, Model Evaluation, Demo.
- **Say:** "The notebook follows the course template. I've already run it from top to bottom, so
  every figure I showed on the slides is an output cell in here. I'm going to the last section,
  Demo."
- **Do:** Click "Demo" in the table of contents.

### 3. The project a learner sees (0:40 to 1:00)

- **Do:** Switch to the browser tab with the project's public page. Scroll once from the intro
  down through the step titles to the end.
- **Say:** "This is the project I'm going to grade, as a learner sees it: AI Finance Agent with
  Amazon Bedrock. It has an intro, four steps, and a conclusion. The model was not trained on this project. It is in
  the held-out test set."
- **Do:** Switch back to the notebook tab.

### 4. The same project as JSON (1:00 to 1:20)

- **Do:** In the file browser, open one project content JSON (a fixture `project.json`). JupyterLab shows it as a collapsible tree. Expand `intro`, then `steps`,
  then one step's `blocks`. Close the tab.
- **Say:** "And this is what the model actually receives. The same content as JSON: an intro, the
  steps, and inside each step a list of typed blocks, paragraphs, code, images, checks. No grade,
  no metadata about who wrote it."

### 5. Read the demo cell (1:20 to 1:50)

- **Do:** Scroll so the whole demo cell is visible. Move the cursor down it as you speak: the
  `load_model` line, the config line, the `load_dataset` call, the `model.predict` line.
- **Say:** "The cell does four things. It loads the saved model from disk. It loads the config.
  It turns the project into a graph with the same pipeline as training: sections become nodes,
  each with its 398 features, and the similarity edges use the threshold cross-validation chose,
  0.6. Then
  it calls predict. DEMO_JSON is set to None, so it takes a project from the held-out test set,
  the one DEMO_INDEX points at. Set DEMO_JSON to a file path and it grades any project."

### 6. Run it (1:50 to 2:05)

- **Do:** Click in the cell. Press Shift+Enter. Wait for the output.
- **Say:** "I'll run it."

### 7. Read the grade (2:05 to 2:35)

- **Do:** Point at the printed lines, top to bottom.
- **Say:** "The model's grade is on this line, next to the true label. The true label is A, and
  the model predicts A. Under it are the four class probabilities: 0.932 for A, 0.050 for B,
  0.003 for C and 0.015 for D. So the model is confident here."
- **Say:** "I did not pick this project. It is the first one in the test set. And an A is the
  easy case: on the test set this model got 23 of the 24 A projects right, and none of the 3 C
  projects."

### 8. The graph, and what drove the grade (2:35 to 3:15)

- **Do:** Scroll to the figure under the printed output.
- **Say:** "Below that is the project's graph. Each dot is a section, in reading order from the
  intro on the left to the conclusion on the right. The solid grey lines join consecutive
  sections. The dashed orange arcs are the other edges: the one from the intro to the conclusion,
  and the similarity edges between sections whose content is close."

- **Do:** Point at the largest, darkest nodes, then at the palest node, then at the colour bar.
- **Say:** "The saved model is the attention network, so I can show where it looked. The colour
  and size of each node is the attention that section received from its neighbours. The intro
  received the most. Then steps 2 to 4, and mission accomplished. Step 1, Before We Start,
  received the least. A caution on reading this: attention shows which sections the model
  weighted most. It is not a full explanation of the grade."

### 9. Back to the slides (3:15 to 3:20)

- **Do:** Switch to the slide deck, slide S24.
- **Say:** "That is the whole path: content JSON in, graph, saved model, grade out. Back to the
  slides for what is wrong with it."

## If something goes wrong on camera

- **`FileNotFoundError` for `narrative_flow_gnn.keras`:** the kernel's working folder is not the
  notebook's folder. Start JupyterLab from the notebook's folder and rerun all cells.
- **`NameError` (for example `load_dataset` or `raw`):** the kernel was restarted. Run all cells
  above the demo first. This takes as long as the full run, so do it before recording.
- **A `UserWarning` about the GRU layer and masking appears higher up:** it is harmless and
  documented in the code notes. It does not come from the demo cell.

## Recording notes

- Zoom or Kaltura, 16:9, share the browser window only.
- The slides and the demo can be recorded as separate takes and joined. If Don wants the cut
  tightened in the studio afterwards, the long-form tools here apply (one-shot-edit for the cut,
  the render review page for sign-off). Nothing is rendered or edited in this turn.
