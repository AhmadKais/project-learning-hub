# %% [markdown]
# # 03 · Logistic regression from scratch
#
# **Read first:** `01_theory/04_logistic.md`

# %%
import math

import numpy as np

x = np.array([1.2, 0.0, 2.0])
w = np.array([0.4, 1.1, -0.3])
b, y, lr = -0.2, 1, 0.1
z = w @ x + b
p = 1 / (1 + math.exp(-z))
print(f"z={z:.3f}  p={p:.4f}  loss={-math.log(p):.4f}")
w = w - lr * (p - y) * x
b = b - lr * (p - y)
print("new w", np.round(w, 4), "new b", round(b, 4), "new p", round(1 / (1 + math.exp(-(w @ x + b))), 4))

# %% [markdown]
# ## The gradient check: does backward agree with the numbers?

# %%
import sys

sys.path.insert(0, "../solution")
from phishguard.ml.logistic import LogisticRegression

rng = np.random.default_rng(0)
X = rng.normal(size=(200, 3))
Y = (X[:, 0] - X[:, 1] > 0).astype(int)
m = LogisticRegression(reg=0.01)
m.start(3)
m.w = np.array([0.3, -0.2, 0.5])
dw, db = m.gradients(X, Y)
for j in range(3):
    m.w[j] += 1e-6
    up = m.loss(X, Y)
    m.w[j] -= 2e-6
    down = m.loss(X, Y)
    m.w[j] += 1e-6
    print(f"w{j}: backward {dw[j]:+.8f}   numeric {(up - down) / 2e-6:+.8f}")

# %% [markdown]
# ## Training on the real URLs, with the callbacks

# %%
import matplotlib.pyplot as plt

import config
from phishguard.ml.callbacks import Checkpoint, EarlyStopping, ReduceLR
from phishguard.ml.pipeline import prepare
from phishguard.ml.scaler import Scaler
from phishguard.ml.trainer import Trainer

df, X, y, (train, val, test) = prepare(config)
scaler = Scaler().fit(X[train])
Z = scaler.transform(X)
model = LogisticRegression(0.1, 0.001)
cp = Checkpoint()
history = Trainer(model, [cp, EarlyStopping(10), ReduceLR(5)], 200).fit(Z[train], y[train], Z[val], y[val])
fig, (a, b2) = plt.subplots(1, 2, figsize=(11, 3.5))
a.plot([h["train_loss"] for h in history], label="train loss")
a.plot([h["val_loss"] for h in history], label="validation loss")
a.legend()
b2.plot([h["val_f1"] for h in history], label="validation F1")
b2.axvline(cp.best_epoch - 1, color="grey", linestyle="--", label="checkpoint")
b2.legend()
plt.show()
print("best epoch", cp.best_epoch, " stopped after", len(history), " last lr", history[-1]["lr"])

# %% [markdown]
# ## The weights tell the story

# %%
from phishguard.ml.extractor import FEATURE_NAMES

for j in np.argsort(-np.abs(model.w)):
    print(f"{FEATURE_NAMES[j]:24s} {model.w[j]:+.3f}")
