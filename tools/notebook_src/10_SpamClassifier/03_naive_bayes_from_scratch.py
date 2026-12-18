# %% [markdown]
# # 03 · Naive Bayes from scratch
#
# **Read first:** `01_theory/04_naive_bayes.md`

# %%
import math

import numpy as np

counts = {"spam": {"free": 3, "win": 2, "lunch": 0, "meet": 0},
          "ham": {"free": 1, "win": 0, "lunch": 2, "meet": 3}}
alpha = 1
prob = {}
for c, words in counts.items():
    total = sum(words.values()) + alpha * len(words)
    prob[c] = {w: (n + alpha) / total for w, n in words.items()}
    print(c, {w: round(p, 3) for w, p in prob[c].items()})

msg = ["free", "win"]
score = {c: math.log(0.5) + sum(math.log(prob[c][w]) for w in msg) for c in prob}
print("log scores:", {c: round(s, 3) for c, s in score.items()})
print("P(spam) =", round(1 / (1 + math.exp(-(score["spam"] - score["ham"]))), 3))

# %% [markdown]
# ## Why logs: multiply 300 small numbers

# %%
print("0.01 ** 300 =", 0.01 ** 300)
print("300 * log(0.01) =", 300 * math.log(0.01))

# %% [markdown]
# ## On the real messages - four lines of numpy

# %%
import sys

sys.path.insert(0, "../solution")
import config
from model.data import load_messages, stratified_split
from model.email_parser import parse
from model.features import FeatureEngineer
from model.metrics import precision_recall
from model.tokenizer import Tokenizer, load_stopwords

texts, y = load_messages(config.CFG["data"]["messages"])
train, val, test = stratified_split(y, 42)
tok = Tokenizer(load_stopwords(config.CFG["data"]["stopwords"]))
fe = FeatureEngineer(tok, 2000).fit([parse(texts[i]) for i in train])
X, Xv = fe.transform([parse(texts[i]) for i in train]), fe.transform([parse(texts[i]) for i in val])
yt, yv = y[train], y[val]


def nb(alpha):
    c = np.vstack([np.asarray(X[yt == k].sum(axis=0)).ravel() for k in (0, 1)]) + alpha
    log_prob = np.log(c / c.sum(axis=1, keepdims=True))
    log_prior = np.log([np.mean(yt == 0), np.mean(yt == 1)])
    s = np.asarray(Xv @ log_prob.T) + log_prior
    return 1 / (1 + np.exp(-(s[:, 1] - s[:, 0]))), log_prob


for a in [0.01, 0.1, 0.5, 1.0]:
    p, _ = nb(a)
    pr, rc = precision_recall(yv, p, 0.5)
    print(f"alpha {a:4}: precision {pr:.3f}  recall {rc:.3f}")

# %% [markdown]
# ## The strongest spam words and ham words (log-odds)

# %%
_, log_prob = nb(0.1)
odds = log_prob[1] - log_prob[0]
names = fe.feature_names()
print("spam:", [names[j] for j in np.argsort(-odds)[:15]])
print("ham: ", [names[j] for j in np.argsort(odds)[:15]])

# %% [markdown]
# **Try:** remove the hand features (use only the first 2,000 columns). Does recall change?
