# %% [markdown]
# # 02 · Split by time, then turn bookings into numbers
#
# **Read first:** `01_theory/02_time_split.md` and `03_features.md`

# %%
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

CSV = Path("../solution/data/hotel_bookings.csv")
if not CSV.exists():
    CSV = Path("../solution/data/sample_bookings.csv")
df = pd.read_csv(CSV)
y = df["is_canceled"].values
MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August",
          "September", "October", "November", "December"]

# %% [markdown]
# ## 1. One number for year and month

# %%
month = df["arrival_date_month"].map({m: i + 1 for i, m in enumerate(MONTHS)})
ym = (df["arrival_date_year"] * 100 + month).values
print(ym[:3], "...", ym[-3:])
train = np.where(ym < 201701)[0]
val = np.where((ym >= 201701) & (ym < 201704))[0]
test = np.where(ym >= 201704)[0]
for name, idx in [("train", train), ("validation", val), ("test", test)]:
    print(f"{name:10s} {len(idx):6,} bookings  {y[idx].mean():.1%} cancelled")

# %% [markdown]
# ## 2. The cancel rate moves in time

# %%
months = sorted(set(ym))
rates = [y[ym == m].mean() * 100 for m in months]
plt.figure(figsize=(10, 3))
plt.plot(range(len(months)), rates, "o-")
plt.xticks(range(len(months)), [str(m) for m in months], rotation=70, fontsize=7)
plt.axvline(months.index(201701) - 0.5, color="grey", ls=":")
plt.axvline(months.index(201704) - 0.5, color="grey", ls=":")
plt.ylabel("% cancelled")
plt.title("train | validation | test")
plt.show()

# %% [markdown]
# ## 3. log(1 + x) for skewed numbers

# %%
lt = df["lead_time"].values
fig, ax = plt.subplots(1, 2, figsize=(9, 3))
ax[0].hist(lt, bins=50)
ax[0].set_title("lead_time")
ax[1].hist(np.log1p(lt), bins=50)
ax[1].set_title("log(1 + lead_time)")
plt.show()
print([round(float(np.log1p(v)), 2) for v in [0, 9, 99, 737]])

# %% [markdown]
# ## 4. Rare countries become "other" - counted on TRAIN only

# %%
counts = df["country"].iloc[train].value_counts()
keep = sorted(counts[counts >= 500].index)
print(len(keep), "countries kept:", keep)
country = df["country"].where(df["country"].isin(keep), "other")
print(country.value_counts().head())

# %% [markdown]
# ## 5. One-hot and scaling

# %%
onehot = pd.get_dummies(df["deposit_type"]).astype(float)
print(onehot.head(3))
X = np.column_stack([np.log1p(df[["lead_time", "adr"]].clip(lower=0)).values, onehot.values])
mean, std = X[train].mean(axis=0), X[train].std(axis=0)
Xs = (X - mean) / std
print("train mean after scaling:", Xs[train].mean(axis=0).round(6))
print("test mean after scaling: ", Xs[test].mean(axis=0).round(3), " <- not 0, and that is fine")

# %% [markdown]
# The test mean is not exactly 0: the test months are a little different. We do NOT re-fit on
# test - the server will also see new bookings with the old mean and std.
#
# **Try:** change 500 to 200 in step 4. How many countries now?
