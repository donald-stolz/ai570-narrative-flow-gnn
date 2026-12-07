Note for the comparison: TF-IDF + LR is refit on 100% of the training split, the Keras models on 85% (the other 15% is their early-stopping set), so the Keras models see fewer training projects.

**Interpretation.**

- **The targets were not met.** The GAT chosen by cross-validation grades 73.7% of the test projects exactly right (target 85%) and 89.5% within one tier (target 90%). Only the sequence-edges GCN passes 90% within one tier (92.1%).
- **The graph did not help.** All six models score between 71.1% and 76.3% accuracy, a difference of two test projects, and TF-IDF + LR is the highest. This agrees with the CV table.
- **Author type explains the accuracy.** The reference row, which predicts A for every NextWork project and D for every community project, also scores 71.1% with the same C/D recall (0.375). The models do add ordering information: their QWK is 0.71 to 0.77 against 0.52 for the reference.
- **C is not learned.** No model recalls any of the 3 C projects, and both confusion matrices below grade all three as B. D recall is 0.6 (3 of 5) for five of the six models. No C or D project is graded A.
- **By source and author type (second table below).** 23 of the 38 test projects are rule-A projects and every model gets all of them right; on the other 15 the GAT gets 5 right. Only 9 test projects carry a human grade (6 graded by Donald Stolz, 3 blind review grades), and the GAT gets 5 of those right, so the headline accuracy mostly reflects the rule and should not be read as accuracy against human judgement. Every model misses all 6 test projects whose label comes from NextWork's automated evaluation. Inside the NextWork group no model flags any of the 5 C/D projects; the 3 that are flagged are community D projects.
