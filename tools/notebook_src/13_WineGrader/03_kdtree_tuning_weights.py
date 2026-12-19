# %% [markdown]
# # 03 · The k-d tree, the tuning grid and the learned weights
#
# **Read first:** `01_theory/04_kdtree.md`, `05_honest_evaluation.md` and `06_tuning_weights_callbacks.md`

# %%
import sys
import time

sys.path.insert(0, "../solution")
import numpy as np
import matplotlib.pyplot as plt

import config
from ml.folds import stratified_kfold
from ml.loader import find_duplicates, load_both, to_grade
from ml.scaler import make_scaler

X, quality, _ = load_both(config)
keep = find_duplicates(X, quality) < 0
X, y = X[keep], np.array([to_grade(q) for q in quality[keep]])
tr, te = stratified_kfold(y, 5, 42)[0]
s = make_scaler("zscore").fit(X[tr])
A, B = s.transform(X[tr]), s.transform(X[te])

# %% [markdown]
# ## The tree finds exactly the same neighbours

# %%
from ml.index import LinearIndex
from ml.kdtree import KDTreeIndex

lin = LinearIndex().build(A, np.ones(12), 1)
tree = KDTreeIndex(16).build(A, np.ones(12), 1)
same = sum(lin.query(v, 15) == tree.query(v, 15) for v in B[:300])
print(f"same neighbours: {same} of 300")
print(f"distances per query: linear {lin.mean_calcs():.0f}, tree {tree.mean_calcs():.0f}")

# %% [markdown]
# ## The curse of dimensionality

# %%
from ml.analysis import correlations
from ml.prune import curve

order = np.argsort(-np.abs(correlations(X[tr], y[tr])))
rows = curve(A, B[:200], order, 1, 15, 16)
for r in rows:
    print(f"{r['features']:2d} features: the tree measures {r['share']:.1%} of the wines")
plt.plot([r["features"] for r in rows], [r["share"] for r in rows], "o-")
plt.xlabel("features kept")
plt.ylabel("share of wines measured")
plt.show()

# %%
t = time.perf_counter()
for v in B[:200]:
    lin.query(v, 15)
t_lin = (time.perf_counter() - t) / 200 * 1000
t = time.perf_counter()
for v in B[:200]:
    tree.query(v, 15)
print(f"linear {t_lin:.2f} ms, tree {(time.perf_counter() - t) / 200 * 1000:.2f} ms per wine")

# %% [markdown]
# ## The grid on the training part (inner folds only)

# %%
from ml.tuning import tune_knn

t = time.perf_counter()
best, table = tune_knn(X[tr], y[tr], config, 0)
print(f"{len(table)} settings in {time.perf_counter() - t:.1f} s -> {best}")
for alpha in config.ALPHAS:
    rows = [r for r in table if r["scaling"] == best["scaling"] and r["p"] == best["p"] and r["alpha"] == alpha]
    plt.plot([r["k"] for r in rows], [r["macro_f1"] for r in rows], "o-", label=f"alpha {alpha}")
plt.xlabel("k")
plt.ylabel("macro-F1 (inner CV)")
plt.legend()
plt.show()

# %% [markdown]
# ## The incremental trick is exact

# %%
from ml.fold_distances import FoldDistances
from ml.metrics import powered_matrix

f = FoldDistances(A[:3000], y[tr][:3000], A[3000:], y[tr][3000:], np.ones(12), 1)
f.commit(7, 0.0, f.changed(7, 0.0))
print("incremental = from scratch:", np.allclose(f.D, powered_matrix(A[3000:], A[:3000], f.w, 1)))

# %% [markdown]
# ## Learning the weights, with callbacks

# %%
from ml.callbacks import HistoryLogger
from ml.weights import learn_weights

log = HistoryLogger()
t = time.perf_counter()
w, score = learn_weights(A, y[tr], best["k"], best["p"], best["alpha"], config, [log])
print(f"{time.perf_counter() - t:.0f} s")
for row in log.rows:
    print(f"round {row['step']}: macro-F1 {row['score']:.4f}")
print({n: v for n, v in zip(config.FEATURES, w) if v != 1})

# %% [markdown]
# **Try:** is the gain real? Predict the test part with these weights and with all-1 weights.

# %%
from ml.knn import KNNClassifier
from ml.scores import macro_f1

for name, weights in [("learned", w), ("all 1", np.ones(12))]:
    m = KNNClassifier(best["k"], best["p"], best["alpha"], weights).fit(A, y[tr])
    print(f"{name:8s} test macro-F1 {macro_f1(y[te], m.predict(B)):.3f}")
