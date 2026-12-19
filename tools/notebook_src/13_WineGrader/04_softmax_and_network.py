# %% [markdown]
# # 04 · Softmax and a small network, with backpropagation
#
# **Read first:** `01_theory/07_softmax_and_network.md`

# %%
import sys

sys.path.insert(0, "../solution")
import numpy as np
import matplotlib.pyplot as plt

from ml.netfit import class_weights, softmax

print("softmax(2.6, 1.1, 0.3) =", np.round(softmax(np.array([[2.6, 1.1, 0.3]])), 3))
print("softmax(1000, 1000, 0) =", softmax(np.array([[1000.0, 1000, 0]])))

# %% [markdown]
# ## The data and the class weights

# %%
import config
from ml.folds import stratified_kfold
from ml.loader import find_duplicates, load_both, to_grade
from ml.scaler import make_scaler

X, quality, _ = load_both(config)
keep = find_duplicates(X, quality) < 0
X, y = X[keep], np.array([to_grade(q) for q in quality[keep]])
tr, te = stratified_kfold(y, 5, 42)[0]
s = make_scaler("zscore").fit(X[tr])
A, B = s.transform(X[tr]), s.transform(X[te])
print("class weights low/medium/high:", np.round(class_weights(y[tr]), 2))

# %% [markdown]
# ## The gradient check

# %%
from ml.mlp import NeuralNetClassifier

net = NeuralNetClassifier(config, hidden=8)
net.start(12)
cw = class_weights(y[tr])
grads = net.backward(net.forward(A[:50]), y[tr][:50], cw)
for name, p, g in zip(["W1", "b1", "W2", "b2"], net.params(), grads):
    old = p.flat[1]
    p.flat[1] = old + 1e-6
    up = net.loss(A[:50], y[tr][:50], cw)
    p.flat[1] = old - 1e-6
    down = net.loss(A[:50], y[tr][:50], cw)
    p.flat[1] = old
    print(f"{name}: backward {g.flat[1]:+.8f}   numbers {(up - down) / 2e-6:+.8f}")

# %% [markdown]
# ## Training with early stopping

# %%
from ml.scores import summary
from ml.softmax import SoftmaxClassifier

models = {"softmax": SoftmaxClassifier(config), "network H=32": NeuralNetClassifier(config, 32, 0.05, 0)}
for name, m in models.items():
    m.fit(A, y[tr])
    r = summary(y[te], m.predict(B))
    print(f"{name:13s} best epoch {m.best_epoch:3d} of {len(m.history)}  macro-F1 {r['macro_f1']:.3f}"
          f"  recall high {r['recall_high']:.3f}")
h = models["network H=32"].history
plt.plot([r["train_loss"] for r in h], label="train")
plt.plot([r["val_loss"] for r in h], label="validation")
plt.axvline(models["network H=32"].best_epoch - 1, color="grey", ls="--")
plt.xlabel("epoch")
plt.ylabel("weighted cross-entropy")
plt.legend()
plt.show()

# %% [markdown]
# ## Without early stopping: the network learns the training wines by heart

# %%
import types

long = types.SimpleNamespace(**{k: getattr(config, k) for k in dir(config) if k.isupper()})
long.NET_PATIENCE, long.EPOCHS = 1000, 300
m = NeuralNetClassifier(long, 64, 0.1, 0).fit(A, y[tr])
h = m.history
print(f"epoch 300: train loss {h[-1]['train_loss']:.3f}, validation loss {h[-1]['val_loss']:.3f}")
print(f"but the best validation loss was at epoch {m.best_epoch} - and that is what was kept")

# %% [markdown]
# ## Against k-NN on the same test part

# %%
from ml.knn import KNNClassifier

r = summary(y[te], KNNClassifier(15, 1, 0.5).fit(A, y[tr]).predict(B))
print(f"k-NN          macro-F1 {r['macro_f1']:.3f}  recall high {r['recall_high']:.3f}")

# %% [markdown]
# **Try:** remove the class weights (make `class_weights` return ones). What happens to the
# recall of the high wines?
