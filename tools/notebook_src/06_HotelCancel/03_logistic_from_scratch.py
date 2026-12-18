# %% [markdown]
# # 03 · Logistic regression from scratch
#
# **Read first:** `01_theory/04_logistic.md`
#
# The features come from the project's `Encoder` (notebook 02 showed how it works).
# Here we write the model: forward, backward, step - with numpy only.

# %%
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

sys.path.insert(0, "../solution")
from ml.pipeline import prepare  # noqa: E402

CSV = Path("../solution/data/hotel_bookings.csv")
if not CSV.exists():
    CSV = Path("../solution/data/sample_bookings.csv")
enc, (tr, ytr), (va, yva), (te, yte) = prepare(CSV)
X, Xv, Xt = enc.transform(tr), enc.transform(va), enc.transform(te)
names = enc.feature_names()
print("train", X.shape, " validation", Xv.shape, " test", Xt.shape)

# %% [markdown]
# ## 1. One step by hand (the table in the theory chapter)

# %%
def sigmoid(z):
    return 1 / (1 + np.exp(-np.clip(z, -30, 30)))


w, b, x, yy = np.array([0.8, -0.5]), -0.2, np.array([1.5, 1.0]), 1
p = sigmoid(x @ w + b)
print(f"p = {p:.4f}  loss = {-np.log(p):.4f}")
w, b = w - 0.1 * (p - yy) * x, b - 0.1 * (p - yy)
p2 = sigmoid(x @ w + b)
print(f"new w = {w.round(4)}  new b = {b:.4f}  new p = {p2:.4f}  new loss = {-np.log(p2):.4f}")

# %% [markdown]
# ## 2. The model and the gradient check

# %%
LAM = 1e-4


def loss(w, b, X, y):
    p = np.clip(sigmoid(X @ w + b), 1e-12, 1 - 1e-12)
    return -np.mean(y * np.log(p) + (1 - y) * np.log(1 - p)) + LAM / 2 * np.sum(w ** 2)


def gradients(w, b, X, y):
    e = (sigmoid(X @ w + b) - y) / len(y)
    return X.T @ e + LAM * w, e.sum()


rng = np.random.default_rng(0)
w, b = rng.normal(size=X.shape[1]) * 0.1, 0.0
gw, gb = gradients(w, b, X[:50], ytr[:50])
eps, j = 1e-6, 0
w1, w2 = w.copy(), w.copy()
w1[j] += eps
w2[j] -= eps
numeric = (loss(w1, b, X[:50], ytr[:50]) - loss(w2, b, X[:50], ytr[:50])) / (2 * eps)
print(f"formula {gw[j]:.8f}   numeric {numeric:.8f}")

# %% [markdown]
# ## 3. Train with mini-batches of 128

# %%
def auc(y, p):
    order = np.argsort(p)
    ranks = np.empty(len(p))
    ranks[order] = np.arange(1, len(p) + 1)
    n1, n0 = y.sum(), len(y) - y.sum()
    return (ranks[y == 1].sum() - n1 * (n1 + 1) / 2) / (n1 * n0)


w, b = np.zeros(X.shape[1]), 0.0
history = []
for epoch in range(1, 11):
    order = rng.permutation(len(ytr))
    for i in range(0, len(order), 128):
        idx = order[i:i + 128]
        gw, gb = gradients(w, b, X[idx], ytr[idx])
        w, b = w - 0.05 * gw, b - 0.05 * gb
    history.append((loss(w, b, X, ytr), loss(w, b, Xv, yva), auc(yva, sigmoid(Xv @ w + b))))
    print(f"epoch {epoch:2d}  train {history[-1][0]:.4f}  val {history[-1][1]:.4f}"
          f"  val auc {history[-1][2]:.3f}")
plt.plot([h[0] for h in history], label="train")
plt.plot([h[1] for h in history], label="validation")
plt.legend()
plt.show()

# %% [markdown]
# ## 4. The honest number, and the weights

# %%
pt = sigmoid(Xt @ w + b)
print(f"test AUC {auc(yte, pt):.3f}   test accuracy {((pt >= 0.5) == yte).mean():.3f}")
top = np.argsort(np.abs(w))[::-1][:10]
plt.barh([names[j] for j in top][::-1], w[top][::-1])
plt.title("largest weights: + pushes to cancel, - to come")
plt.show()

# %% [markdown]
# **Try:** set `LAM = 0.1` and run sections 2-4 again. What happens to the weights and the AUC?
