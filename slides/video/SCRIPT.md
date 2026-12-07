# AI 570 final project video: spoken script

Final, 2026-12-06. Written from the executed run. Keyed to the slide ids in OUTLINE.md. First
person; each presenter reads their own sections. Slides run in the order of this file. S11a, S15 and S16 are backup
slides at the end, not narrated.

- Every number comes from `brief/RESULTS.md`, `brief/LABELS.md`, or the sourced table in
  `notes/NOTES.md`. Read the numbers as written. Do not round them further.
- *Italic lines* are directions, not spoken.
- Two passages are still Don's to write: the last lines of S26 and all of S26a. Each has a
  suggested draft, marked as a suggestion.
- Times are per slide at about 140 words a minute.

---

## S1. Title (0:10)

Hello, I'm Don Stolz, and this is the Team 10 final project for AI 570, Deep Learning: a Graph
Neural Network Evaluator for Narrative Flow.

## S2. Two minutes: why this project (1:05)

NextWork is a learning platform where people build hands-on technical projects, step by step. I
work there as a project writer. The projects come from the company's own writers, and from
community authors who start from an LLM project generator. Together that is more projects than
anyone can review by hand.

Some of those projects are technically correct and still hard to follow. The intro promises one
thing, the steps wander, and the ending does not pay it off. NextWork calls that quality narrative
flow.

So here is the idea. A project is not a flat piece of text. Its sections refer to each other. I
turn each project into a graph, with the sections as nodes, and I train a graph neural network to
grade it from A to D.

And I ask one question: does the graph actually help, or does a simpler model that reads the same
content do just as well?

## S3. Context and introduction (0:25)

Narrative flow asks one question about a project. Does the main path build the one thing the
project promises? Each step should make or use that thing, and the promise should be delivered by
the last step. A project can be technically correct and still fail that test. That is the quality
I wanted a model to grade.

## S4. Problem and challenges (1:00)

The problem statement is this. The input is a project's content, stored as JSON. The output is a
narrative-flow grade: A, B, C or D. That is graph classification with four ordered classes. The
proposal set two targets: 85 percent exact accuracy, and 90 percent within one tier of the true
grade.

There are three challenges. The business one: more projects than people can review. The data
one: there are no ready-made grades. The proposal planned to label about 400 projects by hand,
and the labels turned out to be the hardest part. And the modelling one: the dataset is small,
and the grades that matter most are C and D, because those projects need an editor. So I also
report a simpler task: pass, meaning A or B, against flag, meaning C or D.

## S5. Related work and state of the art (0:55)

Three papers shaped the project.

Nadeem and colleagues, in 2019, studied essay scoring with networks that model discourse
structure. One finding matters here: with little training data, simpler models can do better than
complex ones. Keep that in mind for the results.

Farag and colleagues, in 2018, modelled coherence by learning how neighbouring sentences relate,
and tested on essays made incoherent on purpose.

Liu and colleagues, in 2023, built graphs for documents and used a graph convolutional network to
assess coherence. That is the closest work to mine.

All three study essays. Mine applies the idea to hands-on technical projects, where the unit is a
section, not a sentence. And the dataset was collected for this project. It has not been used in
any other published work.

## S5a. Overview of solution and contributions (0:40)

Here is the solution in one line. A project's content JSON becomes a graph of its sections, and a
graph neural network reads that graph and outputs a grade.

There are four contributions. First, the pipeline from JSON to graph. Second, graph convolution
and graph attention layers that I wrote in Keras from the original papers. Third, three baselines
that see the same content with less structure, so I can test whether the graph helps. Fourth,
one evaluation protocol for all of them, and a saved model that grades a new project.

## S5b. Importance and impacts (0:20)

Why does this matter? For NextWork, a grade on every project points editors at the weak projects
first. For learners, it means fewer published projects that are hard to follow. And for the
research, this tests an idea from essay grading on step-by-step technical instructions, with
little labeled data.

## S6. Dataset: source and collection (0:25)

The data is NextWork projects, and I cleared its use for this course. I collected it read-only.

The dataset has 450 projects. 249 were written by the NextWork team, and 201 by community
authors. That is the mix the proposal asked for. What I could not get is a grade for every one of
them, and that is the next slide.

## S7. One project as data (0:40)

Here is what one project looks like as data. Each record has an id, a title, a URL, an author
type, and the content itself.

The content has a fixed shape: an intro, a list of steps, a section called the secret mission, a
section called mission accomplished, which is the conclusion, and sometimes a closing section
called before you go.

Each section is a list of typed blocks, such as paragraphs, code and images. The parser collects
each section's text and a count of its block types.

## S8. Where the A to D grades come from (1:15)

The grades were the hardest part. Of the 450 projects, 188 have a grade, and they come from four
sources.

The first is my own review. I graded 51 projects against a rubric. A means the promise is kept
and every main step builds toward it. D means the promise is not kept, or fewer than half the
steps build toward it.

The second is 11 blind human scores that NextWork's project review already had, mapped to the
four grades.

The third is NextWork's automated evaluation, for 26 recent projects. I used the share of
narrative-flow rules a project passes. These are weaker than a human grade.

The fourth is a rule. The 100 projects the NextWork team wrote for version 1 of the platform were
hand-written and reviewed before release, so I graded all of them A.

I also tested large language models as graders for the other 262 projects. Their agreement with
human grades stayed under 45 percent in every round, and I required 61, so none of those grades
are used.

## S9. The dataset as used (0:45)

Here is the labeled set the models saw: 188 projects. 119 are A, 30 are B, 13 are C and 26 are D.
So it is small, and it is uneven.

*Point at the stacked bar: grade by label source.*

Two things on this chart matter later. More than half of the labels, 100 of 188, are that one
rule, and they are all A. And grade is tied to who wrote the project. Of the 161 labeled NextWork
projects, 118 are A. Of the 27 labeled community projects, 18 are D.

A project has between 7 and 17 sections, with a median of 10. That is the number of nodes in each
graph.

## S10. Data preprocessing: from JSON to graph nodes (1:00)

Now the preprocessing, where a project turns into a graph. Each section becomes a node: the
intro, every step, the secret mission, mission accomplished, and before you go when it exists.

The main part of a node's features is a sentence embedding of its text, from a pretrained encoder
called all-MiniLM-L6-v2, which maps text to 384 numbers. The encoder is frozen. I do not train
it.

There is one catch. This encoder reads at most 256 word pieces and silently drops the rest. So I
split each section into chunks of at most 250, embed each chunk, and average the vectors.

To that I add 14 structural features: the section's position, its type, the log of its word
count, and log counts of seven block types, such as code and images. That gives 398 features per
node.

## S11. Data preprocessing: edges (0:50)

The edges turn a list of sections into a graph, and there are three kinds.

First, sequence edges: every section is linked to the one before it and the one after it.

Second, one edge between the intro and mission accomplished, because a good conclusion answers
the opening.

Third, similarity edges. Two sections that are not neighbours get an edge when the cosine
similarity of their embeddings passes a threshold. The threshold is 0.6, 0.7 or 0.8, chosen by
cross-validation.

*Point at the histogram, then the three dashed lines.*

The median similarity between non-neighbour sections is 0.56. About 40 percent of those pairs
pass 0.6, about 18 percent pass 0.7, and under 4 percent pass 0.8. So the threshold decides how
dense the graph is.

## S12. Methodology: five models, each seeing more structure (1:10)

Now the methodology. There are five models, and I think of them as a ladder. Each rung sees more
of the project's structure than the one below.

The bottom rung is TF-IDF with logistic regression. It is not deep learning. It sees which words
appear and nothing about structure.

Next is a mean-pooled MLP. It averages the node features and classifies the average. It sees the
same features as the graph networks, but no order and no edges.

Third is a bidirectional GRU. It reads the sections in order, so it sees sequence, but no graph.

Then the two graph networks: a graph convolutional network, or GCN, and a graph attention
network, or GAT.

The results tables have two more rows. One is the GCN without the similarity edges, an ablation.
The other is a reference that is not a model. I'll explain it when it appears.

The deep models are small on purpose, because there are only 150 projects to train on.

## S13. Model selection and parameters (0:45)

Keras has no built-in graph layers, so I wrote both from the original papers.

The GCN layer follows Kipf and Welling. Each node averages its neighbours and passes the result
through a learned weight matrix. Two layers let information travel two hops.

The GAT layer follows Veličković and colleagues. It is the same idea, except that each node
learns how much weight to give each neighbour, through attention with four heads.

A readout then pools the nodes into one vector per project, and a softmax layer outputs the four
grade probabilities. Both networks use dropout and L2 weight decay. Cross-validation tunes the
similarity threshold and the layer sizes.

## S14. Network training, validation and testing (1:05)

Every model goes through the same protocol.

I hold out 20 percent of the labeled projects once as a test set. That is 150 projects to train
on and 38 to test on. The split is stratified by grade and grouped, so a project and any
near-copy of it land on the same side, and so do all the projects by one community author.

On the 150 I run five-fold cross-validation, which chooses the settings by macro-F1. The Keras
models use Adam, cross-entropy loss, balanced class weights, and early stopping on a separate
stopping set. Each model is then refit and scored once on the test set.

The metrics are exact accuracy and within-one-tier accuracy, which are the proposal's targets.
Macro-F1, which weights every grade equally. Quadratic weighted kappa, which punishes a miss by
two tiers more than a miss by one. And recall on C and D.

## S17. Cross-validation: model selection (0:50)

This table is the five-fold cross-validation, as a mean and a standard deviation over the folds.
It has six rows: the five models, and the GCN without similarity edges.

*Point at the macro-F1 column, then the error bars.*

Look at macro-F1. The six means run from 0.44 to 0.48. The standard deviations across folds run
from 0.06 to 0.11. So the differences between models are smaller than the spread within each one.
Cross-validation does not separate them.

It still makes the choices. It picked a threshold of 0.7 for the GCN and 0.6 for the GAT. Between
the two graph networks it picked the GAT, at 0.47 against 0.46, and that is the model I save. The
best baseline is the mean-pooled MLP, at 0.48.

## S18. Test set: all models (1:15)

These are the held-out test results, on 38 projects: six model rows, and one reference row at the
bottom.

The graph attention network graded 73.7 percent of the test projects exactly right, and 89.5
percent within one tier. The targets were 85 and 90. Neither was met. The within-one target was
missed by one project.

It is also no better than the simpler models. All six score between 71.1 and 76.3 percent, a
range of two projects. The highest is TF-IDF with logistic regression, which sees no structure at
all.

Now the bottom row. It is not a model. I call it author type only. It predicts A for every
project written by the NextWork team and D for every community project, without reading a word.
It scores 71.1 percent, the same as two of the trained models. The models do beat it on kappa,
0.71 to 0.77 against 0.52. On plain accuracy they do not.

By grade, every model gets almost every A right, and no model gets a single C right.

## S19. Where the models go wrong (0:55)

These are the confusion matrices for the attention network on the left and the mean-pooled MLP,
the best baseline in cross-validation, on the right. Rows are the true grade, columns the
predicted grade.

For the attention network: of 24 A projects, 23 are graded A. Of 6 B projects, 2 are right, 2 are
graded C and 2 are graded D. All 3 C projects are graded B. Of 5 D projects, 3 are right and 2
are graded B.

So four misses are two tiers off, and C is the grade the model has not learned. One good sign: no
C or D project was graded A.

The two matrices differ by one B project. The graph network and the model with no order and no
edges make almost the same decisions.

## S20. Similarity edges and the pass / flag task (1:00)

Two more results. First, the ablation: the GCN with and without the similarity edges.

In cross-validation, the similarity edges move macro-F1 from 0.440 to 0.451. That is about a
tenth of the spread across folds. On the test set both versions score 73.7 percent. So the
similarity edges give no measurable gain.

Second, pass against flag: which projects should an editor look at? The test set has 8 C or D
projects. Every model flags 3 of them. ROC AUC is between 0.85 and 0.89 for the models, and 0.67
for the author-type reference.

Here is the catch. The 3 projects the models catch are all community D projects, and the
reference catches the same 3. Among NextWork-authored projects there are 5 C or D projects in
the test set, and no model flags any of them.

## S21. Outcomes and findings: graph structure did not measurably help (1:15)

So, the question I started with: does the graph structure help?

On this dataset, I cannot show that it does. In cross-validation the gaps between models are
inside the spread across folds. On the test set, a simple baseline matches the graph networks,
and so does a reference that only knows who wrote the project. That agrees with what Nadeem and
colleagues found for small datasets. And the targets of 85 and 90 percent were not met.

*Point at the by-source table.*

This table shows where the accuracy comes from. 23 of the 38 test projects are version 1 projects
that are A by rule, and every model gets all 23 right. On the other 15, the attention network
gets 5 right. That is 33 percent. Of the 6 test projects graded by the automated evaluation,
every model gets all 6 wrong. Only 9 of the 38 carry a human grade, and on those the attention
network gets 5 right.

So the headline accuracy mostly measures the rule and the author, and not narrative flow.

## S22. What the code does (0:30)

Before the demonstration, a quick map of the code. Everything is in one Jupyter notebook that
follows the course template and runs top to bottom in about 12 minutes.

It parses each project, embeds the sections, builds the graphs, runs the cross-validation,
evaluates the five models and the ablation, and saves the chosen network. The saved model is the
attention network, with 68,260 parameters, in a file under one megabyte.

## S23. Demonstration (3:20)

*Switch to the notebook. The click-by-click steps and the words for each are in DEMO.md. Target
3:20. Short form:*

Now the demonstration. I'm going to take one NextWork project from the test set, turn it into a
graph, run the saved model on it, read the grade, and then look at which sections the model
weighted most.

*DEMO.md steps 1 to 7: the folder, the notebook, the project page, its JSON, the demo cell, run
it, read the grade.*

The project is AI Finance Agent with Amazon Bedrock. Its true label is A, and the model predicts
A, with a probability of 0.932.

*DEMO.md step 8: the graph and the attention weights.*

The saved model is the attention network, so I can show where it looked. The intro received the
most attention, then steps 2 to 4 and mission accomplished. Step 1, Before We Start, received the
least. Attention shows which sections the model weighted most. It is not a full explanation of
the grade.

*DEMO.md step 9: back to the slides.*

## S24. Limitations (1:20)

Back to the slides, for what is wrong with this project. The results showed six issues.

One. The test set is not pure human ground truth. 23 of its 38 labels come from the version 1
rule and 6 from the automated evaluation. Only 9 are human grades. So the headline accuracy is
mostly the rule.

Two. Grade and author type are tied together. A rule that only knows who wrote a project matches
every model on accuracy.

Three. C is not learned. There are 13 C projects in total, and none of the 3 in the test set was
recalled.

Four. The models overfit quickly.

*Point at the training history figure.*

The attention network's training accuracy climbs to about 93 percent, while accuracy on the
stopping set stays near 64. The stopping-set loss is lowest around epoch 16 and rises after
that. That is high variance.

Five. The test set is 38 projects. One project moves accuracy by 2.6 points, so the ranking of
the models on it is not reliable.

Six. I could not grow the labeled set with language models, so 262 projects stayed unlabeled.

## S25. Perspectives: what I would do next (0:35)

If I continued this, the first step would not be a bigger model. It would be better labels.

I would get more human grades, chosen to break the tie between grade and author: NextWork
projects that are C and D, and community projects that are A and B. Then I would evaluate inside
each author type.

After that, the model. I would fine-tune the encoder, or build finer graphs with one node per
paragraph or code block, so the model can see flow inside a step.

## S26. Lessons learned (0:50)

Four things I learned.

The labels were harder than the model.

Check the measurement before trusting it. Language models looked like a quick way to grade the
rest of the dataset, until I measured their agreement with human grades.

Add a reference that needs no learning. The author-type row needs no training, and it changed
how I read every other number in the table.

And leakage hides in the data. The duplicate check merged 14 groups of near-copies. Without
grouped splits, those copies would have sat on both sides of the split.

*[TODO-Don: add one or two sentences in your own words on difficulties and on collaboration.
SUGGESTED DRAFT, not yours until you edit it:*
*"The hardest part was not the network. It was getting grades I could trust, and that took most
of the time. [One sentence, in your words, on how you and Storm worked together.]"]*

## S26a. My feedback on the project (0:20)

*[TODO-Don: your own feedback on the final project. Allow about 20 seconds.
SUGGESTED DRAFT, not yours until you edit it:*
*"Choosing our own problem let me work on real data from my job, and that made the project more
useful to me than a set exercise. My one suggestion is an earlier checkpoint on the dataset and
the labels, because that is where most of my time went."]*

## S27. Conclusion (0:40)

To sum up. On 38 held-out projects, the graph attention network graded 73.7 percent exactly right and 89.5
percent within one tier. That is short of the targets, and no better than the simpler models.
Graph structure did not measurably help on this dataset. The models caught 3 of the 8 C and D
test projects, and none of the 3 C projects.

The result I would act on first is the one about labels. A grader is only as good as the grades
it learns from, and these grades were tied to who wrote the project.

## S28. References and credits (0:15)

These are the references. The graph layers are my own implementations of the papers, and the
sentence encoder is used as published, frozen.

Thank you for watching. I'm happy to answer questions in the discussion thread.

---

## S11a. Backup: data preprocessing, cleaning, scaling, imbalance (not narrated)

*Backup slide, not narrated. The text below is what to say if a question asks for it.*

Four more preprocessing steps. A section with no text is dropped, and a project must keep at
least three sections. The eight count features are log-transformed and then standardised, using
the mean and standard deviation of the training graphs only, so nothing leaks from validation or
test. Projects that share a URL, a title, or a nearly identical embedding are put in one group, so
copies stay on one side of every split. That check merged 14 groups. And I did not augment the
data. The uneven grade counts are handled with class weights and stratified splits.

## S15. Backup: can the models learn order at all? (not narrated)

*Backup slide, not narrated. The text below is what to say if a question asks for it.*

Before any real grades existed, I ran one check, borrowed from Farag: I shuffled the steps of
some projects and trained the MLP, the GRU and the GCN to tell originals from shuffled copies.

The mean-pooled MLP scored exactly 50 percent on every seed. It has to, because shuffling does
not change an average. The GCN scored between 76 and 92 percent across three seeds, and the GRU
between 84 and 97.

This used only three projects, so it shows the pipeline can carry an order signal, not that the
signal transfers. Shuffled copies were not used as C or D labels: damage does not look like a
real flow problem.

## S16. Backup: metrics (not narrated)

*Backup slide, not narrated. The metrics are named in S14. The text below is the longer version.*

I report four kinds of metric. Exact accuracy and within-one-tier accuracy, because those are the
proposal's targets. Macro-F1, which weights every grade equally and is what I select models on.
Quadratic weighted kappa, which punishes a miss by two tiers more than a miss by one. And recall
per grade, with C and D recall called out, plus precision, recall and ROC for the pass and flag
task.

---

Supporting files: [OUTLINE.md](OUTLINE.md) · [DEMO.md](DEMO.md) · [notes/NOTES.md](notes/NOTES.md)
