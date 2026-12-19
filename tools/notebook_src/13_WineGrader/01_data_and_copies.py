# %% [markdown]
# # 01 · The wines, the grades and the copies
#
# **Read first:** `01_theory/01_data_and_honesty.md`

# %%
import sys

sys.path.insert(0, "../solution")
import numpy as np
import matplotlib.pyplot as plt

import config
from ml.loader import find_duplicates, load_both, outliers, to_grade

X, quality, errors = load_both(config)
print(X.shape, "wines,", len(errors), "rows refused")
print("red:", int(X[:, 11].sum()), " white:", int((X[:, 11] == 0).sum()))

# %% [markdown]
# ## Score -> grade

# %%
values, counts = np.unique(quality, return_counts=True)
for v, c in zip(values, counts):
    print(f"quality {v}: {c:5d}  -> {config.GRADES[to_grade(v)]}")

# %% [markdown]
# ## The copies
#
# `dup_of[i]` is the row of the first copy, or -1.

# %%
dup_of = find_duplicates(X, quality)
print("copies:", (dup_of >= 0).sum(), f"({(dup_of >= 0).mean():.1%})")
i = int(np.flatnonzero(dup_of >= 0)[0])
print("row", i, "is a copy of row", dup_of[i], ":", np.array_equal(X[i], X[dup_of[i]]))
keep = dup_of < 0
X, quality = X[keep], quality[keep]
y = np.array([to_grade(q) for q in quality])
print("left:", len(X), " shares:", np.round(np.bincount(y) / len(y), 3))

# %% [markdown]
# ## Why copies are a trap for k-NN
#
# Keep the copies, split at random, and the nearest neighbour of a copied test wine is its twin
# at distance 0. Below: 1-NN accuracy with and without the copies.

# %%
from ml.folds import stratified_kfold
from ml.knn import KNNClassifier
from ml.scaler import StandardScaler

Xall, qall, _ = load_both(config)
yall = np.array([to_grade(q) for q in qall])
for name, A, b in [("with copies", Xall, yall), ("copies removed", X, y)]:
    tr, te = stratified_kfold(b, 5, 0)[0]
    s = StandardScaler().fit(A[tr])
    pred = KNNClassifier(1, 1, 0).fit(s.transform(A[tr]), b[tr]).predict(s.transform(A[te]))
    print(f"{name:15s} 1-NN accuracy {np.mean(pred == b[te]):.3f}")

# %% [markdown]
# ## Far values: reported, not deleted

# %%
far = outliers(X, config)
print(len(far), "values more than 5 std from the mean, e.g.", far[:3])

# %% [markdown]
# ## Which features follow the quality?

# %%
from ml.analysis import correlations

corr = correlations(X[:, :11], quality)
for i in np.argsort(-np.abs(corr)):
    print(f"{config.FEATURES[i]:18s} {corr[i]:+.3f}")

# %%
fig, axes = plt.subplots(1, 3, figsize=(12, 3))
for ax, i in zip(axes, [10, 1, 7]):
    for c, colour in zip(range(3), ["#b03a2e", "#b9770e", "#1e8449"]):
        ax.hist(X[y == c, i], bins=30, alpha=0.5, color=colour, density=True, label=config.GRADES[c])
    ax.set_title(config.FEATURES[i])
axes[0].legend()
plt.show()

# %% [markdown]
# **Try:** print the correlation between alcohol and density. What does it mean for a distance
# that counts both?

# %%
print("alcohol vs density:", round(np.corrcoef(X[:, 10], X[:, 7])[0, 1], 3))
