### Credits

- The `GraphConv` and `GraphAttention` layers are our own Keras implementations of the equations in Kipf & Welling (2017) and Veličković et al. (2018); no GNN library code was copied.
- Section embeddings come from the pretrained `all-MiniLM-L6-v2` model through the `sentence-transformers` library (Apache 2.0 licence). It is used frozen, as a feature extractor.
- The TF-IDF and logistic-regression baseline, the metrics and the cross-validation splitters come from scikit-learn; the graph drawing uses networkx.
- The notebook follows the course's *Deep Learning - Template- Code.ipynb*. The project data comes from NextWork; Donald Stolz, a NextWork project writer, cleared its use in this course project.

> *This code is based on the papers above; it does not adapt an existing project's code.*
