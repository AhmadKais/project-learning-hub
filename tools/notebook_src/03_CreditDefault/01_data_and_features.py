# %% [markdown]
# # 01 · The customers and their features
#
# **Read first:** `01_theory/01_data.md` and `02_features.md`

# %%
import sys

sys.path.insert(0, "../solution")
import matplotlib.pyplot as plt
import numpy as np

import config
from ml.loader import read_customers
from ml.preprocess import Preprocessor, signed_log, split

ids, X, y, errors = read_customers(config.DATA_CSV, config.FIELDS)
print(len(ids), "customers,", len(errors), "bad rows, default rate", round(y.mean(), 3))
print("'everyone pays' is right", round(1 - y.mean(), 3), "of the time")

# %% [markdown]
# ## This month's status says the most

# %%
pay0 = X[:, config.FIELDS.index("PAY_0")]
values = sorted(set(pay0))
rates = [y[pay0 == v].mean() for v in values]
plt.bar([str(int(v)) for v in values], rates)
plt.xlabel("PAY_0 (months late now; -2, -1, 0 = no delay)")
plt.ylabel("did not pay next month")
plt.show()
for v, r in zip(values, rates):
    print(int(v), (pay0 == v).sum(), "customers", f"{r:.1%}")

# %% [markdown]
# ## The bills: skewed and sometimes negative. The signed log.

# %%
bill = X[:, config.FIELDS.index("BILL_AMT1")]
print("negative bills:", (bill < 0).sum(), " biggest:", bill.max())
fig, ax = plt.subplots(1, 2, figsize=(10, 3.5))
ax[0].hist(bill, bins=60)
ax[0].set_title("BILL_AMT1")
ax[1].hist(signed_log(bill), bins=60)
ax[1].set_title("signed_log(BILL_AMT1)")
plt.show()
print(signed_log(np.array([0, 9, 999, 250000, -590])).round(3))

# %% [markdown]
# ## The features, and scaling fitted on train only

# %%
train, val, test = split(len(y), config.PARTS, config.SEED)
print(len(train), len(val), len(test))
pre = Preprocessor(config, trend=True, sensitive=False).fit(X[train])
print(len(pre.names), "features:", pre.names)
Z = pre.transform(X)
print("mean on train:", Z[train].mean(axis=0)[:3].round(6), " on test:", Z[test].mean(axis=0)[:3].round(3))

# %% [markdown]
# ## Try it
#
# 1. Make `sensitive=True`. How many features now? Which are new?
# 2. Find a customer whose `delay_trend` is the biggest. What are his six statuses?
# 3. What share of the customers have `bill_to_limit` above 1 (more than the limit)?
