### Problem Statement

* NextWork (https://nextwork.ai/) is a project-based learning platform. Its hands-on projects are written by company authors and by community authors working from an LLM project generator, and there are too many of them to review by hand. One part of NextWork's quality standard is **narrative flow**: whether the intro, the steps and the conclusion connect into one clear story.
* This project grades the narrative flow of a project on an **A–D** scale from the project's content JSON. Each project becomes a graph: its sections are the nodes, and the edges link consecutive sections, the intro to the conclusion, and sections whose content is similar. A **graph neural network (GNN)** reads the graph and outputs a grade.
* The question the results answer is whether the graph structure helps. The GNN is compared with three models that see the same content but less structure: TF-IDF with logistic regression (no structure), a mean-pooled MLP (section features, no order) and a GRU (section order, no graph).
* The proposal's targets are 85% exact accuracy and 90% of predictions within one tier. Detecting C/D projects matters most, because those are the projects that need an editor, so C/D recall and a secondary pass (A/B) vs. flag (C/D) task are reported as well.

* **Keywords:** graph neural network, graph convolutional network, graph attention network, narrative flow, coherence assessment, automated essay scoring, sentence embeddings, multi-class classification
