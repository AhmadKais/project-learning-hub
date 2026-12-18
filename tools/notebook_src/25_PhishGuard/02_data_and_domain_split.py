# %% [markdown]
# # 02 · The data, the features in each class, and the split by domain
#
# **Read first:** `01_theory/02_data_and_domain_split.md`

# %%
import sys

import matplotlib.pyplot as plt
import numpy as np

sys.path.insert(0, "../solution")
import config
from phishguard.ml.dataset import domain_split, load_urls, shared_domains
from phishguard.ml.extractor import FEATURE_NAMES, FeatureExtractor

df = load_urls(config.DATA_CSV)
print(len(df), "URLs,", df["domain"].nunique(), "domains,", f"{df['label'].mean():.0%} phishing")
print(df.sample(5, random_state=1).to_string(max_colwidth=70))

# %% [markdown]
# ## Which domains have the most URLs?

# %%
print(df.groupby("domain").size().sort_values(ascending=False).head(8))

# %% [markdown]
# ## Every feature in both classes
#
# A feature whose two histograms look the same does not help.

# %%
X = FeatureExtractor().matrix(df["url"])
y = df["label"].values
fig, axes = plt.subplots(3, 6, figsize=(16, 7))
for j, ax in enumerate(axes.flat):
    lo, hi = np.percentile(X[:, j], [1, 99])
    bins = np.linspace(lo, hi + 1e-9, 25)
    ax.hist(X[y == 0, j], bins, alpha=0.6, density=True, label="legit")
    ax.hist(X[y == 1, j], bins, alpha=0.6, density=True, label="phishing")
    ax.set_title(FEATURE_NAMES[j], fontsize=8)
    ax.set_yticks([])
axes[0, 0].legend(fontsize=7)
plt.tight_layout()
plt.show()

# %% [markdown]
# ## Correlation between the features

# %%
corr = np.corrcoef(X.T)
plt.figure(figsize=(7, 6))
plt.imshow(corr, cmap="RdBu", vmin=-1, vmax=1)
plt.xticks(range(18), FEATURE_NAMES, rotation=90, fontsize=7)
plt.yticks(range(18), FEATURE_NAMES, fontsize=7)
plt.colorbar()
plt.show()

# %% [markdown]
# ## Split by domain: no site in train and test

# %%
train, val, test = domain_split(df, 42)
print("sizes:", len(train), len(val), len(test))
print("domains in train AND test:", len(shared_domains(df, train, test)))
rows = np.random.default_rng(0).permutation(len(df))
cut = int(0.7 * len(df))
print("with a split by ROW they would share:", len(shared_domains(df, rows[:cut], rows[cut:])))
