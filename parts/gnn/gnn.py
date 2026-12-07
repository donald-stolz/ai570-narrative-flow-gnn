"""Graph layers and GNN models for the narrative-flow grader.

GraphConv follows Kipf & Welling (2017), Eq. 8 with the renormalisation trick of Sec. 2.2;
GraphAttention follows Velickovic et al. (2018), Eqs. 3-6 of Sec. 2.1. Each project is a batch
item: X (batch, n, f) node features, A (batch, n, n) 0/1 adjacency that already holds self-loops,
mask (batch, n) with 1.0 for real nodes and 0.0 for padding. All maths uses keras.ops, so the
layers run on any Keras 3 backend and save/load in the .keras format.
"""
import keras
from keras import layers, ops

_NEG = -1e9   # fill value for masked logits and masked max; finite, so no inf/NaN in gradients


def _split_graph_inputs(inputs):
    """[X, A] or [X, A, mask] -> (X, A, mask). Without a mask, real nodes are those with degree > 0
    (every real node has a self-loop, padding rows are all zero)."""
    if len(inputs) == 3:
        x, a, mask = inputs
    else:
        x, a = inputs
        mask = ops.cast(ops.sum(a, axis=-1) > 0, x.dtype)
    return x, ops.cast(a, x.dtype), ops.cast(mask, x.dtype)


@keras.saving.register_keras_serializable(package="nfgnn")
class GraphConv(layers.Layer):
    """Graph convolution, Kipf & Welling (2017) Eq. 8: Z = D^-1/2 A D^-1/2 X W (+ b).

    A must already contain self-loops (A~ = A + I in the paper); the layer only normalises it.
    Rows with zero degree (padding) get a zero normaliser instead of 1/sqrt(0), and padded node
    outputs are set to zero with the node mask.
    Call: layer([X, A, mask]) or layer([X, A]) -> (batch, n, units).
    """

    def __init__(self, units, activation=None, use_bias=True, kernel_initializer="glorot_uniform",
                 bias_initializer="zeros", kernel_regularizer=None, bias_regularizer=None, **kwargs):
        super().__init__(**kwargs)
        self.units = int(units)
        self.activation = keras.activations.get(activation)
        self.use_bias = use_bias
        self.kernel_initializer = keras.initializers.get(kernel_initializer)
        self.bias_initializer = keras.initializers.get(bias_initializer)
        self.kernel_regularizer = keras.regularizers.get(kernel_regularizer)
        self.bias_regularizer = keras.regularizers.get(bias_regularizer)

    def build(self, input_shape):
        f_in = input_shape[0][-1]
        self.kernel = self.add_weight(name="kernel", shape=(f_in, self.units),
                                      initializer=self.kernel_initializer,
                                      regularizer=self.kernel_regularizer)
        self.bias = (self.add_weight(name="bias", shape=(self.units,),
                                     initializer=self.bias_initializer,
                                     regularizer=self.bias_regularizer)
                     if self.use_bias else None)

    def call(self, inputs):
        x, a, mask = _split_graph_inputs(inputs)
        deg = ops.sum(a, axis=-1)                                          # D~_ii = sum_j A~_ij
        d_inv_sqrt = ops.where(deg > 0, ops.rsqrt(ops.maximum(deg, 1e-12)), 0.0)
        a_hat = d_inv_sqrt[:, :, None] * a * d_inv_sqrt[:, None, :]        # D~^-1/2 A~ D~^-1/2
        out = ops.matmul(a_hat, ops.matmul(x, self.kernel))                # A_hat (X W)
        if self.use_bias:
            out = out + self.bias
        out = self.activation(out)
        return out * mask[:, :, None]

    def get_config(self):
        config = super().get_config()
        config.update({
            "units": self.units,
            "activation": keras.activations.serialize(self.activation),
            "use_bias": self.use_bias,
            "kernel_initializer": keras.initializers.serialize(self.kernel_initializer),
            "bias_initializer": keras.initializers.serialize(self.bias_initializer),
            "kernel_regularizer": keras.regularizers.serialize(self.kernel_regularizer),
            "bias_regularizer": keras.regularizers.serialize(self.bias_regularizer),
        })
        return config


@keras.saving.register_keras_serializable(package="nfgnn")
class GraphAttention(layers.Layer):
    """Multi-head graph attention, Velickovic et al. (2018) Sec. 2.1.

    Per head k: e_ij = LeakyReLU_0.2(a_k^T [W_k h_i || W_k h_j]) (Eq. 3), softmax over the
    neighbours j with A_ij > 0 only (Eq. 2), h'_i = sum_j alpha_ij W_k h_j (Eq. 4). Heads are
    concatenated (Eq. 5, concat=True) or averaged (Eq. 6, concat=False); the activation is applied
    after that. `dropout` is applied to the normalised attention coefficients during training
    (Sec. 3.3). Rows with no neighbours (padding) get all-zero attention, and padded node outputs
    are set to zero.
    Call: layer([X, A, mask]) -> (batch, n, heads*units) or (batch, n, units);
          layer(..., return_attention=True) -> (output, attention (batch, heads, n, n)).
    """

    def __init__(self, units, heads=4, concat=True, dropout=0.0, activation=None, use_bias=True,
                 negative_slope=0.2, kernel_initializer="glorot_uniform",
                 attention_initializer="glorot_uniform", kernel_regularizer=None,
                 attention_regularizer=None, **kwargs):
        super().__init__(**kwargs)
        self.units = int(units)
        self.heads = int(heads)
        self.concat = concat
        self.dropout = float(dropout)
        self.activation = keras.activations.get(activation)
        self.use_bias = use_bias
        self.negative_slope = float(negative_slope)
        self.kernel_initializer = keras.initializers.get(kernel_initializer)
        self.attention_initializer = keras.initializers.get(attention_initializer)
        self.kernel_regularizer = keras.regularizers.get(kernel_regularizer)
        self.attention_regularizer = keras.regularizers.get(attention_regularizer)
        self.attention_dropout = layers.Dropout(self.dropout)

    def build(self, input_shape):
        f_in = input_shape[0][-1]
        # W_k for all heads in one matrix: (f_in, heads * units)
        self.kernel = self.add_weight(name="kernel", shape=(f_in, self.heads * self.units),
                                      initializer=self.kernel_initializer,
                                      regularizer=self.kernel_regularizer)
        # a_k = [a_src || a_dst], so a_k^T [W h_i || W h_j] = a_src . W h_i + a_dst . W h_j
        self.attn_src = self.add_weight(name="attn_src", shape=(self.heads, self.units),
                                        initializer=self.attention_initializer,
                                        regularizer=self.attention_regularizer)
        # clone(): one unseeded initializer instance returns the same values on every call,
        # which would start attn_dst equal to attn_src
        self.attn_dst = self.add_weight(name="attn_dst", shape=(self.heads, self.units),
                                        initializer=self.attention_initializer.clone(),
                                        regularizer=self.attention_regularizer)
        out_dim = self.heads * self.units if self.concat else self.units
        self.bias = (self.add_weight(name="bias", shape=(out_dim,), initializer="zeros")
                     if self.use_bias else None)

    def call(self, inputs, training=None, return_attention=False):
        x, a, mask = _split_graph_inputs(inputs)
        wh = ops.matmul(x, self.kernel)                                     # (b, n, H*F')
        wh = ops.reshape(wh, (ops.shape(wh)[0], ops.shape(wh)[1], self.heads, self.units))
        wh = ops.transpose(wh, (0, 2, 1, 3))                                # (b, H, n, F')
        f_src = ops.sum(wh * self.attn_src[None, :, None, :], axis=-1)      # (b, H, n)
        f_dst = ops.sum(wh * self.attn_dst[None, :, None, :], axis=-1)      # (b, H, n)
        e = ops.leaky_relu(f_src[:, :, :, None] + f_dst[:, :, None, :],
                           negative_slope=self.negative_slope)              # (b, H, n, n)

        # Masked softmax over neighbours j (A_ij > 0). Non-edges are filled with a large finite
        # negative before exp; rows with no edges (padding) end up all zero, not uniform.
        edge = (a > 0)[:, None, :, :]
        e_max = ops.max(ops.where(edge, e, _NEG), axis=-1, keepdims=True)
        num = ops.exp(ops.where(edge, e - e_max, _NEG))
        num = num * ops.cast(edge, num.dtype)
        den = ops.sum(num, axis=-1, keepdims=True)
        alpha = num / ops.where(den > 0, den, 1.0)                          # (b, H, n, n)

        alpha_drop = self.attention_dropout(alpha, training=training)
        out = ops.matmul(alpha_drop, wh)                                    # (b, H, n, F')
        if self.concat:
            out = ops.transpose(out, (0, 2, 1, 3))                          # (b, n, H, F')
            out = ops.reshape(out, (ops.shape(out)[0], ops.shape(out)[1], self.heads * self.units))
        else:
            out = ops.mean(out, axis=1)                                     # (b, n, F')
        if self.use_bias:
            out = out + self.bias
        out = self.activation(out) * mask[:, :, None]
        if return_attention:
            return out, alpha
        return out

    def get_config(self):
        config = super().get_config()
        config.update({
            "units": self.units,
            "heads": self.heads,
            "concat": self.concat,
            "dropout": self.dropout,
            "activation": keras.activations.serialize(self.activation),
            "use_bias": self.use_bias,
            "negative_slope": self.negative_slope,
            "kernel_initializer": keras.initializers.serialize(self.kernel_initializer),
            "attention_initializer": keras.initializers.serialize(self.attention_initializer),
            "kernel_regularizer": keras.regularizers.serialize(self.kernel_regularizer),
            "attention_regularizer": keras.regularizers.serialize(self.attention_regularizer),
        })
        return config


@keras.saving.register_keras_serializable(package="nfgnn")
class MaskedReadout(layers.Layer):
    """Graph-level readout over real nodes: [masked mean || masked max], shape (batch, 2f).

    Padding is ignored in both: the mean divides by the real node count, and the max fills
    padded rows with a large negative before reducing. An all-zero mask gives zeros.
    Call: layer([H, mask]).
    """

    def call(self, inputs):
        h, mask = inputs
        m = ops.cast(mask, h.dtype)[:, :, None]                              # (b, n, 1)
        count = ops.sum(m, axis=1)                                           # (b, 1)
        mean = ops.sum(h * m, axis=1) / ops.maximum(count, 1.0)
        mx = ops.max(ops.where(m > 0, h, _NEG), axis=1)
        mx = ops.where(count > 0, mx, 0.0)
        return ops.concatenate([mean, mx], axis=-1)

    def compute_output_shape(self, input_shape):
        h_shape = input_shape[0]
        return (h_shape[0], 2 * h_shape[-1])


def _graph_inputs(n_features):
    """The three model inputs fixed by INTERFACE.md, with variable max_nodes."""
    x_in = keras.Input(shape=(None, n_features), name="X")
    a_in = keras.Input(shape=(None, None), name="A")
    m_in = keras.Input(shape=(None,), name="mask")
    return x_in, a_in, m_in


def build_gcn(n_features, n_classes, units=(128, 64), dropout=0.3, l2=1e-4, proj_units=None,
              name="gcn"):
    """GCN graph classifier: [Dense projection] -> GraphConv+ReLU layers -> masked mean+max -> softmax.

    proj_units: optional per-node Dense(ReLU) projection of the input features before the first
    GraphConv (None = no projection; the first GraphConv already maps n_features -> units[0]).
    """
    reg = keras.regularizers.L2(l2) if l2 else None
    x_in, a_in, m_in = _graph_inputs(n_features)
    h = layers.Dropout(dropout, name="input_dropout")(x_in)
    if proj_units:
        h = layers.Dense(proj_units, activation="relu", kernel_regularizer=reg, name="proj")(h)
        h = layers.Dropout(dropout, name="proj_dropout")(h)
    for i, u in enumerate(units, start=1):
        h = GraphConv(u, activation="relu", kernel_regularizer=reg, name=f"gcn_{i}")([h, a_in, m_in])
        h = layers.Dropout(dropout, name=f"gcn_{i}_dropout")(h)
    g = MaskedReadout(name="readout")([h, m_in])
    out = layers.Dense(n_classes, activation="softmax", kernel_regularizer=reg, name="grade")(g)
    return keras.Model([x_in, a_in, m_in], out, name=name)


def build_gat(n_features, n_classes, units=32, heads=4, dropout=0.3, l2=1e-4, proj_units=None,
              name="gat"):
    """GAT graph classifier: [Dense projection] -> GraphAttention (heads concatenated, ELU)
    -> GraphAttention (heads averaged, ELU) -> masked mean+max -> softmax.

    `dropout` is used for the layer inputs and for the attention coefficients, as in
    Velickovic et al. (2018) Sec. 3.3.
    """
    reg = keras.regularizers.L2(l2) if l2 else None
    x_in, a_in, m_in = _graph_inputs(n_features)
    h = layers.Dropout(dropout, name="input_dropout")(x_in)
    if proj_units:
        h = layers.Dense(proj_units, activation="relu", kernel_regularizer=reg, name="proj")(h)
        h = layers.Dropout(dropout, name="proj_dropout")(h)
    h = GraphAttention(units, heads=heads, concat=True, dropout=dropout, activation="elu",
                       kernel_regularizer=reg, name="gat_1")([h, a_in, m_in])
    h = layers.Dropout(dropout, name="gat_1_dropout")(h)
    h = GraphAttention(units, heads=heads, concat=False, dropout=dropout, activation="elu",
                       kernel_regularizer=reg, name="gat_2")([h, a_in, m_in])
    h = layers.Dropout(dropout, name="gat_2_dropout")(h)
    g = MaskedReadout(name="readout")([h, m_in])
    out = layers.Dense(n_classes, activation="softmax", kernel_regularizer=reg, name="grade")(g)
    return keras.Model([x_in, a_in, m_in], out, name=name)


def attention_model(gat_model, layer_name=None):
    """Model [X, A, mask] -> attention (batch, heads, n, n) of the first GraphAttention layer
    (or of `layer_name`). The attention layer's weights are copied when this is called, so call
    it after training (get_attention does). Dropout is off at predict time."""
    if layer_name is None:
        layer = next(l for l in gat_model.layers if isinstance(l, GraphAttention))
    else:
        layer = gat_model.get_layer(layer_name)
    # The layer's inputs as a function of the model inputs, then a weight-copied clone of the
    # layer that returns (output, attention). A clone is used because Keras checks each node
    # against the layer's first call, which returned a single tensor.
    feeder = keras.Model(gat_model.inputs, layer.input)
    x_in, a_in, m_in = _graph_inputs(gat_model.inputs[0].shape[-1])
    h = feeder([x_in, a_in, m_in])
    clone = GraphAttention.from_config({**layer.get_config(), "name": f"{layer.name}_att"})
    _, att = clone(h, return_attention=True)
    clone.set_weights(layer.get_weights())
    return keras.Model([x_in, a_in, m_in], att, name=f"{gat_model.name}_attention")


def get_attention(gat_model, X, A, mask, layer_name=None):
    """Attention coefficients (batch, heads, n, n) as a numpy array, for the demo cell.
    Row i holds node i's weights over its neighbours j; each real row sums to 1."""
    return attention_model(gat_model, layer_name).predict([X, A, mask], verbose=0)
