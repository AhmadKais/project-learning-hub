# %% [markdown]
# # 02 · Scaling, distance and the k-NN vote
#
# **Read first:** `01_theory/02_scaling_and_distance.md` and `03_knn_vote_and_imbalance.md`

# %%
import sys

sys.path.insert(0, "../solution")
import numpy as np

from ml.metrics import weighted_minkowski

a, b = np.array([1.0, 2, 3]), np.array([4.0, 6, 3])
print("p=1:", weighted_minkowski(a, b, np.ones(3), 1), " p=2:", weighted_minkowski(a, b, np.ones(3), 2),
      " w=(0,1,1), p=1:", weighted_minkowski(a, b, np.array([0, 1, 1]), 1))

# %% [markdown]
# ## The data, with the copies removed

# %%
import config
from ml.folds import stratified_kfold
from ml.loader import find_duplicates, load_both, to_grade

X, quality, _ = load_both(config)
keep = find_duplicates(X, quality) < 0
X, y = X[keep], np.array([to_grade(q) for q in quality[keep]])
tr, te = stratified_kfold(y, 5, 42)[0]
print("train", len(tr), " test", len(te))
print("ranges before scaling:", dict(zip(config.FEATURES[4:7], np.round(np.ptp(X[tr][:, 4:7], axis=0), 3))))

# %% [markdown]
# ## Scaling: none, min-max, z-score  (the scaler is fitted on the training part only)

# %%
from ml.knn import KNNClassifier
from ml.scaler import make_scaler
from ml.scores import summary

for name in ["none", "minmax", "zscore"]:
    s = make_scaler(name).fit(X[tr])
    r = summary(y[te], KNNClassifier(15, 1, 0).fit(s.transform(X[tr]), y[tr]).predict(s.transform(X[te])))
    print(f"{name:7s} macro-F1 {r['macro_f1']:.3f}  accuracy {r['accuracy']:.3f}")

# %% [markdown]
# ## The vote by hand

# %%
from ml.knn import vote

prior = np.bincount(y[tr]) / len(tr)
print("prior:", np.round(prior, 3))
print("k=3, alpha=0:", vote([0.1, 0.9, 1.0], [2, 1, 1], prior, 0))
print("tie example:", vote([1.0, 1.0, 1.0], [1, 1, 2], np.array([0.4, 0.4, 0.2]), 1))

# %% [markdown]
# ## What alpha does

# %%
s = make_scaler("zscore").fit(X[tr])
A, B = s.transform(X[tr]), s.transform(X[te])
for alpha in [0, 0.5, 1]:
    r = summary(y[te], KNNClassifier(15, 1, alpha).fit(A, y[tr]).predict(B))
    print(f"alpha {alpha}: macro-F1 {r['macro_f1']:.3f}  recall low/medium/high {np.round(r['recall'], 2)}")

# %% [markdown]
# ## One wine and its explanation

# %%
model = KNNClassifier(15, 1, 0.5).fit(A, y[tr])
pred = model.explain(B[0])
print("true:", config.GRADES[y[te][0]], " predicted:", config.GRADES[pred.grade], f"({pred.confidence:.0%})")
for row, label, dist in pred.neighbours[:5]:
    print(f"   wine row {row:5d}  {config.GRADES[label]:6s}  distance {dist:.3f}")

# %% [markdown]
# ## The confusion matrix, and the check against scikit-learn

# %%
from sklearn.neighbors import KNeighborsClassifier

r = summary(y[te], model.predict(B))
print(np.array(r["confusion"]))
ours = KNNClassifier(15, 1, 0).fit(A, y[tr]).predict(B)
theirs = KNeighborsClassifier(15, weights="distance", p=1, algorithm="brute").fit(A, y[tr]).predict(B)
print("the same as scikit-learn:", np.mean(ours == theirs))

# %% [markdown]
# **Try:** k = 1 and k = 61. Which grade suffers most when k is large?
