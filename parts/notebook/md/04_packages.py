import json, os, shutil, tempfile, time, uuid, warnings
from collections import Counter
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import sklearn
import networkx as nx
import tensorflow as tf
import keras
from keras import layers, ops

tf.get_logger().setLevel("ERROR")                    # hide tf.function retracing notices from the CV loop

# The GRU baseline returns one vector per project, so Keras warns that the node mask is not passed on.
# That is expected (padding is still skipped inside the GRU), so the warning is silenced.
warnings.filterwarnings("ignore", message=".*does not support masking.*")

pd.set_option("display.width", 100)        # keeps printed tables inside a PDF page
pd.set_option("display.max_columns", 20)

SEED = 42
GRADES = ["A", "B", "C", "D"]
N_CLASSES = len(GRADES)
SIM_THRESHOLDS = [0.6, 0.7, 0.8]   # similarity-edge thresholds tried in cross-validation

DATA_PATH = Path("data/projects.jsonl")
EMB_PATH = Path("data/embeddings.npz")
DUP_THRESHOLD = 0.95   # projects whose mean section embeddings have cosine >= this share a split group
SMOKE = os.environ.get("NARRATIVE_FLOW_SMOKE") == "1"
if SMOKE:  # development only: synthetic fixture with random labels, never the deliverable run
    DATA_PATH = Path("parts/data/smoke_projects.jsonl")
    EMB_PATH = Path("parts/data/smoke_embeddings.npz")
    DUP_THRESHOLD = None   # smoke records are step subsets of 3 fixtures; the cosine rule would merge them into 3 groups
    print("*" * 78 + "\nSMOKE RUN (NARRATIVE_FLOW_SMOKE=1): this run uses the smoke fixture with RANDOM\n"
          "labels. Every number below is meaningless; it only tests the pipeline.\n" + "*" * 78)
elif not DATA_PATH.exists():
    raise FileNotFoundError(
        f"Dataset not found: expected {DATA_PATH} (full path {DATA_PATH.resolve()}). Unzip the dataset zip "
        "in this notebook's folder; it contains the data/ folder with projects.jsonl and embeddings.npz. "
        "See Readme.txt, 'How to run'.")

print("Python packages:")
for name, mod in [("tensorflow", tf), ("keras", keras), ("scikit-learn", sklearn), ("numpy", np),
                  ("pandas", pd), ("networkx", nx)]:
    print(f"  {name:13s} {mod.__version__}")
print("GPU:", tf.config.list_physical_devices("GPU") or "none (CPU is enough)")
print("Data:", DATA_PATH, "| embeddings:", EMB_PATH)
