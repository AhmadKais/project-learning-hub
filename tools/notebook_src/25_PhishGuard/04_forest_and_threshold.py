# %% [markdown]
# # 04 · The random forest and the threshold
#
# **Read first:** `01_theory/05_callbacks_tuning_forest.md` and `06_threshold_metrics.md`

# %%
import sys

import matplotlib.pyplot as plt
import numpy as np

sys.path.insert(0, "../solution")
import config
from phishguard.ml.evaluator import auc, choose_threshold, metrics, pr_curve
from phishguard.ml.extractor import FEATURE_NAMES
from phishguard.ml.forest import RandomForestModel
from phishguard.ml.logistic import LogisticRegression
from phishguard.ml.pipeline import prepare
from phishguard.ml.scaler import Scaler
from phishguard.ml.trainer import Trainer
from phishguard.ml.callbacks import Checkpoint, EarlyStopping, ReduceLR

df, X, y, (train, val, test) = prepare(config)
Z = Scaler().fit(X[train]).transform(X)
logistic = LogisticRegression(0.1, 0.001)
Trainer(logistic, [Checkpoint(), EarlyStopping(10), ReduceLR(5)], 200).fit(Z[train], y[train], Z[val], y[val])
forest = RandomForestModel(100, None).fit(Z[train], y[train])

# %% [markdown]
# ## Precision-recall curves on validation, with the chosen points

# %%
for name, model in [("logistic", logistic), ("forest", forest)]:
    p = model.predict_proba(Z[val])
    curve = pr_curve(y[val], p)
    t = choose_threshold(y[val], p, 0.90)
    m = metrics(y[val], p, t)
    plt.plot([r for _, _, r in curve], [q for _, q, _ in curve], label=f"{name} (AUC {auc(y[val], p):.3f})")
    plt.scatter([m["recall"]], [m["precision"]], s=60)
    print(f"{name:9s} t={t:.2f}  precision {m['precision']:.3f}  recall {m['recall']:.3f}")
plt.axhline(0.90, color="grey", linestyle="--")
plt.xlabel("recall")
plt.ylabel("precision")
plt.legend()
plt.show()

# %% [markdown]
# ## What the forest finds important (global only - it cannot explain one URL)

# %%
for j in np.argsort(-forest.importances())[:8]:
    print(f"{FEATURE_NAMES[j]:24s} {forest.importances()[j]:.3f}")

# %% [markdown]
# **Try:** a precision floor of 0.95. How much recall do you lose? Would users prefer that?
