### Required packages

The notebook was run with Python 3.14, TensorFlow 2.22 with Keras 3, scikit-learn 1.9, pandas 3, NumPy, matplotlib and networkx. `sentence-transformers` (with PyTorch, CPU build) is only needed to embed projects that are not already in `embeddings.npz`; the dataset zip ships the embeddings for every project, so a re-run does not load the encoder. A GPU is used when one is available, but none is required.

```
python -m venv venv
source venv/bin/activate            # Windows: venv\Scripts\activate
pip install -r requirements.txt     # from the code zip
# optional, only to embed new projects:
pip install torch --index-url https://download.pytorch.org/whl/cpu
pip install sentence-transformers
```

Unzip the dataset zip next to this notebook: it holds a `data/` folder (`data/projects.jsonl`, `data/embeddings.npz`, `data/LABELS.md`). Then run all cells. The first code cell stops with a `FileNotFoundError` naming `data/projects.jsonl` if it is missing (see Readme.txt).
