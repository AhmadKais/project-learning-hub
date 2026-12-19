# %% [markdown]
# # 03 · Softmax, the baselines and calibration
#
# **Read first:** `01_theory/03_softmax_gd.md` and `04_scoring_probabilities.md`

# %%
import sys

sys.path.insert(0, "../solution")
import matplotlib.pyplot as plt
import numpy as np

import config
from ml.callbacks import HistoryLogger
from ml.evaluator import by_group, calibration, report
from ml.models import EloDrawModel, EloSoftmaxModel, FrequencyModel
from ml.pipeline import Data, train_model
from ml.softmax import SoftmaxGD, features

data = Data(config)
y, tr, va, te = data.y, data.train, data.val, data.test

# %% [markdown]
# ## The gradient check

# %%
rng = np.random.default_rng(0)
Z, yy = rng.normal(size=(50, 2)), rng.integers(0, 3, 50)
net = SoftmaxGD()
net.W = rng.normal(size=(2, 3))
dW, _ = net.backward(Z, yy)
eps, worst = 1e-5, 0
for i in range(2):
    for j in range(3):
        net.W[i, j] += eps
        up = net.loss(Z, yy)
        net.W[i, j] -= 2 * eps
        down = net.loss(Z, yy)
        net.W[i, j] += eps
        worst = max(worst, abs((up - down) / (2 * eps) - dW[i, j]))
print("the biggest gap:", worst)

# %% [markdown]
# ## Training with callbacks

# %%
log = HistoryLogger()
rater, model, d = train_model(data, 40, 100, None, 1.0, config, [log])
plt.plot([r["train_loss"] for r in log.rows], label="train")
plt.plot([r["val_loss"] for r in log.rows], label="validation")
plt.axvline(model.stopper.best_epoch, color="gray", linestyle="--")
plt.xlabel("epoch")
plt.ylabel("log loss")
plt.legend()
plt.show()
print("W =", np.round(model.net.W, 3).tolist(), " b =", np.round(model.net.b, 3).tolist())

# %% [markdown]
# ## What the model says for some gaps

# %%
for gap in [0, 100, 200, 400, -200]:
    p = model.predict_proba([gap])[0]
    print(f"d = {gap:5d}   home {p[0]:.1%}   draw {p[1]:.1%}   away {p[2]:.1%}")

# %% [markdown]
# ## Against the baselines (the test years)

# %%
for m in [FrequencyModel().fit(d[tr], y[tr]), EloDrawModel().fit(d[tr], y[tr]), model]:
    print(f"{m.name:18s}", {k: round(v, 4) for k, v in report(m.predict_proba(d[te]), y[te]).items()})

# %% [markdown]
# ## Calibration

# %%
p = model.predict_proba(d[te])
rows = calibration(p[:, 0], y[te] == 0)
plt.plot([0, 1], [0, 1], "--", color="gray")
plt.plot([r["predicted"] for r in rows], [r["actual"] for r in rows], "o-")
plt.xlabel("predicted p(home)")
plt.ylabel("real share of home wins")
plt.show()

# %% [markdown]
# ## By continent and by match kind

# %%
groups = [data.continents.get(data.matches[i].home, "unknown") for i in te]
for g, r in by_group(p, y[te], groups).items():
    print(f"{g:15s} n={r['n']:5d}  log loss {r['log_loss']:.3f}  accuracy {r['accuracy']:.1%}")

# %% [markdown]
# **Try:** train the softmax with only `d/400` (one feature). Does `|d|` help? (The chapter has
# our answer - check it yourself.)

# %%
one = lambda dd: features(dd)[:, :1]
net1 = SoftmaxGD(n_features=1, lr=1.0)
from ml.callbacks import EarlyStopping
stop = EarlyStopping(50)
net1.fit(one(d[tr]), y[tr], one(d[va]), y[va], 3000, [stop])
print("only d:", round(report(net1.forward(one(d[te])), y[te])["log_loss"], 4))
