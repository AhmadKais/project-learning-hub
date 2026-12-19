# %% [markdown]
# # 03 · Softmax from scratch, the callbacks and the choice of k
#
# **Read first:** `01_theory/04_softmax.md` and `05_training_callbacks_tuning.md`

# %%
import numpy as np

z = np.array([2.6, 1.1, 0.3])
p = np.exp(z - z.max())
p /= p.sum()
print("p =", np.round(p, 3), " loss =", round(-np.log(p[0]), 3), " p - one-hot =", np.round(p - [1, 0, 0], 3))

# %% [markdown]
# ## The gradient check

# %%
import sys

sys.path.insert(0, "../solution")
from ml.softmax import SoftmaxClassifier

rng = np.random.default_rng(0)
Z = rng.normal(size=(30, 4))
y = rng.integers(0, 3, 30)
m = SoftmaxClassifier(3, lam=0.01)
m.start(4)
dW, db = m.backward(Z, y)
m.W[1, 2] += 1e-6
up = m.loss(Z, y)
m.W[1, 2] -= 2e-6
down = m.loss(Z, y)
print(f"backward {dW[1, 2]:.10f}   numbers {(up - down) / 2e-6:.10f}")

# %% [markdown]
# ## Training on the faces, with early stopping

# %%
import matplotlib.pyplot as plt

import config
from ml.dataset import labels, split_per_person
from ml.nearest import NearestNeighbour
from ml.pipeline import load_all
from ml.tuning import train_one

X, names = load_all(config)
y = labels(names, sorted(set(names)))
train, val, test = split_per_person(names, config.SEED)
pca, model, history, stopper = train_one(X, y, train, val, 50, 1.0, 0.01, config)
plt.plot([h["train_loss"] for h in history], label="train loss")
plt.plot([h["val_loss"] for h in history], label="validation loss")
plt.axvline(stopper.best_epoch - 1, color="grey", linestyle="--", label="best epoch")
plt.legend()
plt.show()
print("best epoch", stopper.best_epoch, "of", len(history))

# %% [markdown]
# ## Choosing k on validation: softmax vs 1-NN

# %%
for k in (5, 10, 20, 50, 100):
    pca, model, _, _ = train_one(X, y, train, val, k, 1.0, 0.01, config)
    Z = pca.coefficients(X)
    nn = NearestNeighbour(40).fit(Z[train], y[train])
    print(f"k={k:3d}  softmax {(model.predict(Z[val]) == y[val]).mean():.3f}   "
          f"1-NN {(nn.predict(Z[val]) == y[val]).mean():.3f}")
