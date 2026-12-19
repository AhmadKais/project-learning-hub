# %% [markdown]
# # 04 · The small network, fairness and reasons
#
# **Read first:** `01_theory/05_network.md` and `06_fairness_and_reasons.md`

# %%
import sys

sys.path.insert(0, "../solution")
import numpy as np

import config
from ml.explainer import Explainer
from ml.fairness import by_group, gap, groups_of
from ml.metrics import auc
from ml.models import LogisticGD, SmallMLP
from ml.pipeline import Data
from ml.threshold import ThresholdPicker
from ml.trainer import train
from ml.tuning import fit_logistic, fit_network

# %% [markdown]
# ## XOR: what a line cannot learn

# %%
rng = np.random.default_rng(2)
X = rng.normal(size=(800, 2))
yx = ((X[:, 0] > 0) ^ (X[:, 1] > 0)).astype(int)
log = train(LogisticGD(2), X[:600], yx[:600], X[600:], yx[600:], lr=1.0, epochs=200)
net = train(SmallMLP(2, hidden=16, seed=0), X[:600], yx[:600], X[600:], yx[600:], lr=0.1, epochs=60, batch=32)
print("logistic AUC", round(auc(yx[600:], log.predict_proba(X[600:])), 3),
      " network AUC", round(auc(yx[600:], net.predict_proba(X[600:])), 3))

# %% [markdown]
# ## Both models on the customers

# %%
data = Data(config)
y, tr, va, te = data.y, data.train, data.val, data.test
pre, Z = data.features(config, trend=True, sensitive=False)
logistic, _ = fit_logistic(Z[tr], y[tr], Z[va], y[va], 1.0, 0.0, config)
network, best = fit_network(Z[tr], y[tr], Z[va], y[va], 8, 0.05, config)
for name, m in [("logistic", logistic), ("network", network)]:
    print(name, "validation AUC", round(auc(y[va], m.predict_proba(Z[va])), 4))

# %% [markdown]
# ## Fairness: errors by group (validation customers)

# %%
p = network.predict_proba(Z[va])
t = ThresholdPicker(config.CALL_COST, config.MISS_COST).pick(y[va], p)
groups = groups_of(data.X[va], config.FIELDS, config)
for by in ("sex", "age", "marriage"):
    rows = by_group(y[va], p, np.array(groups[by]), t)
    for r in rows:
        print(f"{by:9s} {r['group']:8s} n={r['n']:5d}  FPR {r['fpr']:.1%}  FNR {r['fnr']:.1%}  AUC {r['auc']:.3f}")
    print(f"  FPR gap {gap(rows, 'fpr'):.1%}")

# %% [markdown]
# ## Three reasons for one customer

# %%
explain = Explainer(logistic, pre, config)
for i in np.argsort(-p)[:3]:
    customer = dict(zip(config.FIELDS, data.X[va][i]))
    print(f"risk {p[i]:.0%}:", explain.reasons(customer))

# %% [markdown]
# ## Try it
#
# 1. Train with `sensitive=True` and compare the FPR gap by sex.
# 2. Train a network with 32 hidden neurons. Is it better on validation?
# 3. Find a customer with a low risk. What are his reasons (are there any)?
