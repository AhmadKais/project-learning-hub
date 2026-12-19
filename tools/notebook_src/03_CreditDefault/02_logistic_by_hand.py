# %% [markdown]
# # 02 · Logistic regression, by hand and on 21,000 customers
#
# **Read first:** `01_theory/03_logistic_gd.md`

# %%
import sys

sys.path.insert(0, "../solution")
import matplotlib.pyplot as plt
import numpy as np

import config
from ml.callbacks import HistoryLogger
from ml.metrics import auc
from ml.models import LogisticGD, sigmoid
from ml.pipeline import Data
from ml.trainer import train

# %% [markdown]
# ## One step by hand (the chapter's example)

# %%
m = LogisticGD(2)
m.w, m.b = np.array([0.5, -0.25]), np.array(0.0)
X1, y1 = np.array([[1.0, 2.0]]), np.array([1])
for step in range(3):
    m.backward(X1, y1)
    print(f"p = {m.forward(X1)[0]:.3f}  loss = {m.loss(X1, y1):.3f}  dw = {m.grads['w']}")
    m.step(0.1)

# %% [markdown]
# ## The gradient check

# %%
rng = np.random.default_rng(0)
Xs, ys = rng.normal(size=(40, 5)), rng.integers(0, 2, 40)
m = LogisticGD(5, lam=0.01)
m.w = rng.normal(size=5)
m.backward(Xs, ys)
eps = 1e-6
for i in range(5):
    old = m.w[i]
    m.w[i] = old + eps
    up = m.loss(Xs, ys)
    m.w[i] = old - eps
    down = m.loss(Xs, ys)
    m.w[i] = old
    num = (up - down) / (2 * eps)
    print(f"w{i}: numeric {num:+.8f}  backward {m.grads['w'][i]:+.8f}  gap {abs(num - m.grads['w'][i]) / (abs(num) + abs(m.grads['w'][i])):.1e}")

# %% [markdown]
# ## AUC by hand

# %%
print(auc([0, 0, 1, 1], [0.1, 0.4, 0.35, 0.8]))

# %% [markdown]
# ## On the real customers

# %%
data = Data(config)
pre, Z = data.features(config, trend=True, sensitive=False)
tr, va = data.train, data.val
log = HistoryLogger()
model = train(LogisticGD(Z.shape[1]), Z[tr], data.y[tr], Z[va], data.y[va], lr=1.0, epochs=200, callbacks=[log])
plt.plot([r["train_loss"] for r in log.rows], label="train")
plt.plot([r["val_loss"] for r in log.rows], label="validation")
plt.xlabel("epoch")
plt.ylabel("loss")
plt.legend()
plt.show()
print("validation AUC", round(auc(data.y[va], model.predict_proba(Z[va])), 4))
for n, w in sorted(zip(pre.names, model.w), key=lambda t: -abs(t[1]))[:6]:
    print(f"{n:15s} {w:+.3f}")

# %% [markdown]
# ## Try it
#
# 1. Train with lr = 2.0. What happens to the loss curve?
# 2. Break `backward` on purpose (forget `/ n`) in a copy and run the gradient check.
# 3. Plot `sigmoid` from -6 to 6.
