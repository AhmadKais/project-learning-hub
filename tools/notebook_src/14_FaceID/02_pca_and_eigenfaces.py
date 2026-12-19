# %% [markdown]
# # 02 · PCA, the Gram trick and power iteration
#
# **Read first:** `01_theory/02_pca_gram_trick.md` and `03_power_iteration.md`

# %%
import sys

import numpy as np

sys.path.insert(0, "../solution")
from ml.power_iteration import top_eigen

G = np.array([[2.0, 1.0], [1.0, 2.0]])
v = np.array([1.0, 0.0])
for step in range(1, 6):
    v = G @ v
    v = v / np.linalg.norm(v)
    print(step, np.round(v, 3), round(v @ G @ v, 4))
print("numpy:", np.linalg.eigh(G)[0][::-1])

# %% [markdown]
# ## The Gram trick on three "photos" of four pixels

# %%
X = np.array([[1.0, 2, 3, 4], [2, 2, 3, 3], [4, 3, 2, 1]])
A = X - X.mean(axis=0)
vals, vecs = top_eigen(A @ A.T, 2)
face = A.T @ vecs[:, 0]
face /= np.linalg.norm(face)
print("small matrix 3 x 3 -> value", round(vals[0], 4), "eigenface", np.round(face, 3))
big = np.linalg.eigh(A.T @ A)
print("big matrix 4 x 4   -> value", round(big[0][-1], 4), "vector  ", np.round(big[1][:, -1], 3))

# %% [markdown]
# ## The real eigenfaces (240 training photos)

# %%
import matplotlib.pyplot as plt

import config
from ml.dataset import load_olivetti, split_per_person
from ml.pca import PCA

X, names = load_olivetti(config.OLIVETTI)
train, val, test = split_per_person(names, config.SEED)
pca = PCA(100).fit(X[train])
fig, axes = plt.subplots(2, 9, figsize=(12, 3.2))
axes[0, 0].imshow(pca.mean.reshape(64, 64), cmap="gray")
axes[0, 0].set_title("mean")
axes[1, 0].axis("off")
for i in range(16):
    ax = axes[i // 8, i % 8 + 1]
    ax.imshow(pca.faces[:, i].reshape(64, 64), cmap="RdBu_r")
    ax.set_title(f"#{i + 1}", fontsize=8)
for ax in axes.flat:
    ax.set_xticks([])
    ax.set_yticks([])
plt.show()

# %% [markdown]
# ## Are our eigenvalues right?

# %%
G = (X[train] - pca.mean) @ (X[train] - pca.mean).T
exact = np.linalg.eigh(G)[0][::-1][:100]
print("largest relative gap:", np.abs(pca.values - exact).max() / exact[0])

# %% [markdown]
# ## A test face rebuilt from k numbers

# %%
x = X[test[0]]
fig, axes = plt.subplots(1, 5, figsize=(10, 2.4))
axes[0].imshow(x.reshape(64, 64), cmap="gray")
axes[0].set_title("original")
for ax, k in zip(axes[1:], (5, 20, 50, 100)):
    z = (x - pca.mean) @ pca.faces[:, :k]
    ax.imshow((pca.mean + z @ pca.faces[:, :k].T).reshape(64, 64), cmap="gray")
    ax.set_title(f"k = {k}  ({pca.explained()[k - 1]:.0%})")
for ax in axes:
    ax.axis("off")
plt.show()
