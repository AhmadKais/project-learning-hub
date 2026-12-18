# %% [markdown]
# # 04 · Logistic regression, the threshold and 5-fold CV
#
# **Read first:** `01_theory/05_logistic.md` and `06_metrics_threshold_cv.md`

# %%
import sys

import matplotlib.pyplot as plt
import numpy as np

sys.path.insert(0, "../solution")
import config
from model.callbacks import Checkpoint, EarlyStopping, LossLogger
from model.data import load_messages, stratified_split
from model.email_parser import parse
from model.features import FeatureEngineer
from model.logreg import LogRegClassifier
from model.metrics import auc, precision_recall
from model.naive_bayes import NBClassifier
from model.tokenizer import Tokenizer, load_stopwords

texts, y = load_messages(config.CFG["data"]["messages"])
train, val, test = stratified_split(y, 42)
tok = Tokenizer(load_stopwords(config.CFG["data"]["stopwords"]))
fe = FeatureEngineer(tok, 2000).fit([parse(texts[i]) for i in train])
X, Xv = fe.transform([parse(texts[i]) for i in train]), fe.transform([parse(texts[i]) for i in val])

# %% [markdown]
# ## Training with callbacks: the loss curve

# %%
log = LossLogger()
model = LogRegClassifier(lr=2.0, lam=1e-5, epochs=150)
model.fit(X, y[train], Xv, y[val], [EarlyStopping(5), Checkpoint(), log])
plt.plot([h["train_loss"] for h in log.history], label="train")
plt.plot([h["val_loss"] for h in log.history], label="validation")
plt.xlabel("epoch")
plt.ylabel("loss")
plt.legend()
plt.show()
print("stopped after", len(log.history), "epochs; validation AUC", round(auc(y[val], model.forward(Xv)), 4))

# %% [markdown]
# ## Precision and recall for every threshold

# %%
nb = NBClassifier(0.1).fit(X, y[train])
ts = np.round(np.arange(0.05, 1.0, 0.01), 2)
for name, p in [("naive bayes", nb.predict_proba(Xv)), ("logreg", model.forward(Xv))]:
    pr = [precision_recall(y[val], p, t) for t in ts]
    plt.plot([r for _, r in pr], [p for p, _ in pr], label=name)
plt.axhline(0.98, color="grey", linestyle="--")
plt.xlabel("recall")
plt.ylabel("precision")
plt.legend()
plt.show()

# %% [markdown]
# ## The rule: the highest recall with precision >= 0.98

# %%
p = nb.predict_proba(Xv)
for t in [0.5, 0.55, 0.56, 0.6, 0.7, 0.8, 0.9]:
    pr, rc = precision_recall(y[val], p, t)
    print(f"t={t:.2f}  precision {pr:.3f}  recall {rc:.3f}  {'OK' if pr >= 0.98 else ''}")

# %% [markdown]
# ## 5-fold cross-validation (about 10 seconds)

# %%
from model.comparator import ModelComparator

keep = np.array(sorted(list(train) + list(val)))
cfg = dict(config.CFG)
cv = ModelComparator(cfg).cross_validate([texts[i] for i in keep], y[keep],
                                         on_fold=lambda k, f: print("fold", k, "done"))
for name, m in cv.items():
    print(f"{name:12s} " + "  ".join(f"{k} {v[0]:.3f}±{v[1]:.3f}" for k, v in m.items()))

# %% [markdown]
# The difference in F1 between the models is smaller than the std: on this data they are
# equally good. **Try:** lr = 0.1 - how many epochs, and what F1?
