"""Baselines for the narrative-flow grader: TF-IDF + logistic regression, a mean-pooled MLP, and a GRU.

Each Keras builder follows the shared interface: inputs X (None, None, n_features),
A (None, None, None) and mask (None, None), in that order, and a softmax over n_classes.
The baselines declare A but never use it, so they show what the GNN gains from graph structure.
"""
import keras
from keras import layers, ops
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline


# ---------------------------------------------------------------- TF-IDF + logistic regression

def fit_tfidf_lr(texts, y, class_weight="balanced", C=1.0):
    """Fit TF-IDF (word 1-2 grams) + logistic regression on whole-project text; returns the Pipeline."""
    min_df = 2
    try:
        TfidfVectorizer(ngram_range=(1, 2), min_df=min_df).fit(texts)
    except ValueError:  # too few documents for any term to appear twice
        min_df = 1
    pipeline = Pipeline([
        ("tfidf", TfidfVectorizer(sublinear_tf=True, ngram_range=(1, 2), min_df=min_df,
                                  max_features=20000)),
        ("lr", LogisticRegression(max_iter=2000, class_weight=class_weight, C=C)),
    ])
    return pipeline.fit(texts, y)


# ---------------------------------------------------------------- custom layers

@keras.saving.register_keras_serializable(package="nfgnn")
class BaselineMaskedMeanPool(layers.Layer):
    """Mean of node features over real nodes only: sum(X * mask) / max(count, 1)."""

    def call(self, inputs):
        x, mask = inputs
        m = ops.expand_dims(ops.cast(mask, x.dtype), -1)           # (batch, nodes, 1)
        total = ops.sum(x * m, axis=1)                               # (batch, features)
        count = ops.maximum(ops.sum(m, axis=1), 1.0)                 # all-zero mask -> divide by 1
        return total / count

    def compute_output_shape(self, input_shape):
        x_shape = input_shape[0]
        return (x_shape[0], x_shape[2])

    def get_config(self):
        return super().get_config()


@keras.saving.register_keras_serializable(package="nfgnn")
class BaselineBoolMask(layers.Layer):
    """Turns the float node mask (1.0 real, 0.0 padding) into the boolean mask Keras RNNs expect."""

    # The argument is not called `mask`: Keras reserves that name in call() for implicit masks.
    # No compute_output_shape, so Keras traces call() and keeps the bool dtype.
    def call(self, inputs):
        return ops.greater(inputs, 0.5)

    def get_config(self):
        return super().get_config()


def _graph_inputs(n_features):
    """The three inputs every model declares, in interface order."""
    x_in = keras.Input(shape=(None, n_features), name="X")
    a_in = keras.Input(shape=(None, None), name="A")
    mask_in = keras.Input(shape=(None,), name="mask")
    return x_in, a_in, mask_in


# ---------------------------------------------------------------- Keras builders

def build_mlp(n_features, n_classes, hidden=128, dropout=0.3):
    """Masked mean of node features -> Dense -> Dropout -> softmax. No graph, no order (ignores A)."""
    x_in, a_in, mask_in = _graph_inputs(n_features)
    h = BaselineMaskedMeanPool(name="masked_mean")([x_in, mask_in])
    h = layers.Dense(hidden, activation="relu", name="hidden")(h)
    h = layers.Dropout(dropout, name="dropout")(h)
    out = layers.Dense(n_classes, activation="softmax", name="grade")(h)
    return keras.Model([x_in, a_in, mask_in], out, name="mlp_baseline")


def build_gru(n_features, n_classes, units=64, dropout=0.3, bidirectional=True):
    """GRU over the sections in order, skipping padded nodes -> Dropout -> softmax. Order, no graph (ignores A)."""
    x_in, a_in, mask_in = _graph_inputs(n_features)
    bool_mask = BaselineBoolMask(name="bool_mask")(mask_in)
    rnn = layers.GRU(units, name="gru")
    if bidirectional:
        rnn = layers.Bidirectional(rnn, name="bi_gru")
    # Keras then warns "does not support masking ... destroy the mask": the GRU returns one vector,
    # so there is no mask to pass on. The mask is still applied inside the GRU (padded steps skipped).
    h = rnn(x_in, mask=bool_mask)
    h = layers.Dropout(dropout, name="dropout")(h)
    out = layers.Dense(n_classes, activation="softmax", name="grade")(h)
    return keras.Model([x_in, a_in, mask_in], out, name="gru_baseline")
