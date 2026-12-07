Graph Neural Network Evaluator for Narrative Flow
AI 570 Deep Learning, Fall 2026, Team 10: Donald Stolz, Storm Stokes

Abstract
NextWork publishes hands-on technical projects written by staff and community authors, too many
to review by hand. This project grades the narrative flow of a project (how clearly its intro,
steps and conclusion connect) on an A-D scale from the project's content JSON. Each project becomes
a graph: sections are nodes with sentence-embedding features (all-MiniLM-L6-v2), and edges link
consecutive sections, the intro and the conclusion, and sections with similar content. A graph
convolutional network and a graph attention network, written as custom Keras layers, are compared
with TF-IDF + logistic regression, a mean-pooled MLP and a bidirectional GRU on a held-out test
set, with 5-fold group cross-validation for model selection. A GCN with sequence edges only is
added as an ablation, so the result tables have six model rows.
Result: on 38 held-out projects the graph attention network chosen by cross-validation graded
73.7% exactly right and 89.5% within one tier (targets: 85% and 90%). All six models scored
between 71.1% and 76.3%, and a reference that uses only the author type scored 71.1%, so the
graph structure did not measurably help on this dataset of 188 labeled projects. Only 9 of the
38 test projects carry a human grade (the rest are labeled by a rule or by NextWork's automated
evaluation); on those 9 the network got 5 right.

Files
  Donald Stolz-Storm Stokes-Code.zip     notebook with outputs, narrative_flow_gnn.keras (saved model),
                                         narrative_flow_gnn_config.json, requirements.txt
  Donald Stolz-Storm Stokes-dataset.zip  data/projects.jsonl (projects and labels), data/embeddings.npz
                                         (cached section embeddings), data/LABELS.md (label sources)

How to run
  1. Unzip both zips into the same folder. The result is the notebook next to a data/ folder, so
     data/projects.jsonl sits beside the notebook. If it is missing, the notebook stops with a
     FileNotFoundError that names the expected path.
  2. python -m venv venv && source venv/bin/activate      (Windows: venv\Scripts\activate)
     pip install -r requirements.txt
     (Python 3.14 needs TensorFlow 2.22; older Pythons work with TensorFlow 2.20 or newer.)
  3. jupyter lab "Donald Stolz-Storm Stokes-Code.ipynb" and run all cells, or headless:
     jupyter nbconvert --to notebook --execute "Donald Stolz-Storm Stokes-Code.ipynb"
  4. Demo: the Demo section loads narrative_flow_gnn.keras and grades one project. The custom graph
     layers are defined in the notebook, so run the cells above the demo first; the saved model does
     not load in a bare Python session. To grade a new project, set DEMO_JSON = "path/to/project.json"
     (a NextWork content JSON). A project that is not in embeddings.npz is embedded with
     sentence-transformers (pip install torch sentence-transformers), which downloads the
     all-MiniLM-L6-v2 model once.
