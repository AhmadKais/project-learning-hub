# %% [markdown]
# # 03 · From a risk to a call: the threshold by cost
#
# **Read first:** `01_theory/04_threshold_and_tuning.md`

# %%
import sys

sys.path.insert(0, "../solution")
import matplotlib.pyplot as plt
import numpy as np

import config
from ml.metrics import report, roc_curve
from ml.pipeline import Data
from ml.threshold import ThresholdPicker
from ml.tuning import fit_logistic

# %% [markdown]
# ## The chapter's five customers

# %%
y5, p5 = np.array([1, 1, 0, 1, 0]), np.array([0.9, 0.6, 0.45, 0.35, 0.05])
picker = ThresholdPicker(10, 50, grid=np.array([0.1, 0.3, 0.4, 0.5]))
print(picker.table(y5, p5), "->", picker.pick(y5, p5))

# %% [markdown]
# ## A logistic model on the real customers

# %%
data = Data(config)
pre, Z = data.features(config, trend=True, sensitive=False)
y, tr, va, te = data.y, data.train, data.val, data.test
model, epoch = fit_logistic(Z[tr], y[tr], Z[va], y[va], 1.0, 0.0, config)
p_val = model.predict_proba(Z[va])
print("best epoch", epoch)

# %% [markdown]
# ## Precision and recall for every threshold

# %%
ts = np.arange(0.05, 0.9, 0.05)
reports = [report(y[va], p_val, t) for t in ts]
plt.plot(ts, [r["precision"] for r in reports], label="precision")
plt.plot(ts, [r["recall"] for r in reports], label="recall")
plt.xlabel("threshold")
plt.legend()
plt.show()

# %% [markdown]
# ## The cost: a call 10, a missed debt 50
#
# (This is the logistic model, so its cheapest threshold is lower than the network's 0.33 in the
# chapter: every model spreads its risks differently, and every model gets its own threshold.)

# %%
picker = ThresholdPicker(config.CALL_COST, config.MISS_COST)
table = picker.table(y[va], p_val)
t = picker.pick(y[va], p_val)
plt.plot([a for a, _ in table], [c for _, c in table])
plt.axvline(t, color="gray", linestyle="--")
plt.xlabel("threshold")
plt.ylabel("cost on the validation customers")
plt.show()
print("cheapest threshold", t, "cost", picker.cost(y[va], p_val, t))
for call, miss in [(10, 20), (10, 50), (10, 100), (10, 1000)]:
    print(call, miss, ThresholdPicker(call, miss).pick(y[va], p_val))

# %% [markdown]
# ## The ROC curve

# %%
fpr, tpr = roc_curve(y[va], p_val)
plt.plot(fpr, tpr)
plt.plot([0, 1], [0, 1], "--", color="gray")
plt.xlabel("payers we call")
plt.ylabel("defaulters we find")
plt.show()

# %% [markdown]
# ## Try it
#
# 1. A call costs 5. Where does the threshold go?
# 2. At the chosen threshold, how many of the 4,500 validation customers do we call?
# 3. Why is the threshold picked on `va` and not on `te`?
