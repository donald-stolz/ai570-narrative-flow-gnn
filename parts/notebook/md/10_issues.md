### Issues / Improvements

1. **Small dataset.** A few hundred graphs is small for a deep model, and a test set of a few dozen projects gives noisy scores. Cross-validation spreads are reported next to the test numbers for that reason.
2. **Mixed label sources.** 100 of the 188 labels come from one rule (every v1 NextWork project is an A), 62 are human grades and 26 come from NextWork's automated evaluation. Every model got all 6 automated-evaluation test projects wrong, which suggests those labels do not follow the same standard as the human grades. More human-graded projects, especially C and D, are the most valuable improvement.
3. **Class imbalance.** Published projects are reviewed before release, so C and D projects are expected to be rarer than A and B. Balanced class weights counter this in training, but C/D recall then rests on few test examples.
4. **Frozen, truncating encoder.** The sentence encoder is not fine-tuned, and it reads at most 256 word pieces at a time, so long sections are embedded in chunks and averaged. That keeps the whole section but blurs its internal order. Fine-tuning the encoder end to end, or block-level graphs (one node per paragraph or code block), would let the model see flow inside a step.
5. **Similarity edges are fixed.** The edge threshold is tuned, but the edges themselves are not learned. Learning the graph structure, or letting the attention layer choose among all section pairs, is a possible extension.

**Seen in the results:**

6. **Author type is a shortcut.** Most A grades are NextWork projects and most D grades are community projects, and a reference that uses author type alone matches every model on accuracy (71.1%). A fair test needs C and D projects from NextWork authors and A and B projects from community authors, graded by the same person.
7. **Grade C is not learned.** There are 13 C projects in total, and none of the 3 in the test set was recalled by any model.
8. **Overfitting.** On 128 training graphs the GAT's training accuracy climbs to about 93% while accuracy on the early-stopping set stays near 64%, and the stopping loss is lowest around epoch 16.
9. **Automatic labeling did not work.** We tried large language models as graders to label the 262 unlabeled projects. Their exact agreement with held-out human grades stayed under 45%, so their grades were not used. Narrative flow is hard to grade consistently even with a written rubric.
