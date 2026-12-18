# %% [markdown]
# # 01 · The bookings and the leak
#
# **Read first:** `01_theory/01_leakage.md`
#
# 1. load the 119,390 bookings
# 2. see which bookings are cancelled more often
# 3. find the column that gives away the answer
#
# The full file is not in the repo. Run `python download_data.py` in `solution/` once.

# %%
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

CSV = Path("../solution/data/hotel_bookings.csv")
if not CSV.exists():
    CSV = Path("../solution/data/sample_bookings.csv")  # 3,000 rows, numbers will differ
df = pd.read_csv(CSV)
y = df["is_canceled"].values
print(len(df), "bookings,", len(df.columns), "columns")
print(f"cancelled: {y.mean():.1%}")

# %% [markdown]
# ## 1. Booked long ahead = cancelled more often

# %%
bins = [0, 7, 30, 90, 180, 365, 1000]
names, rates = [], []
for a, b in zip(bins, bins[1:]):
    mask = (df["lead_time"] >= a) & (df["lead_time"] < b)
    names.append(f"{a}-{b}" if b < 1000 else f"{a}+")
    rates.append(y[mask].mean() * 100)
    print(f"{names[-1]:>8} days: {rates[-1]:5.1f}% cancelled  ({mask.sum():,} bookings)")
plt.bar(names, rates)
plt.ylabel("% cancelled")
plt.xlabel("days booked ahead")
plt.show()

# %% [markdown]
# ## 2. The deposit surprise
#
# Bookings with a **non-refundable** deposit are cancelled MORE. Why? Look at who they are.

# %%
for d in df["deposit_type"].unique():
    m = (df["deposit_type"] == d).values
    print(f"{d:12s} {m.sum():6,} bookings  {y[m].mean():6.1%} cancelled")
nonref = df[df["deposit_type"] == "Non Refund"]
print("\nnon-refundable bookings by segment:")
print(nonref["market_segment"].value_counts(normalize=True).round(3).head(3))

# %% [markdown]
# Most of them are **group** bookings made by agents, and groups cancel blocks of rooms.
# The deposit does not cause the cancellation. Correlation is not cause.
#
# ## 3. The leak check: one column alone
#
# For each value of a column: the cancel rate. Guess "cancelled" when the rate is at least 0.5.
# How often is the guess right?

# %%
def column_score(values, y):
    v = pd.Series(values)
    if pd.api.types.is_numeric_dtype(v) and v.nunique() > 30:
        v = pd.qcut(v, 20, labels=False, duplicates="drop")
    v = v.astype(str)
    rate = pd.DataFrame({"v": v, "y": y}).groupby("v")["y"].mean()
    guess = (v.map(rate) >= 0.5).astype(int)
    return (guess.values == y).mean()


scores = {c: column_score(df[c].values, y) for c in df.columns if c != "is_canceled"}
top = sorted(scores.items(), key=lambda t: -t[1])[:8]
for c, s in top:
    print(f"{c:28s} {s:.3f}" + ("   <-- leak!" if s > 0.98 else ""))

# %% [markdown]
# `reservation_status` guesses **100%**. It says Canceled / Check-Out / No-Show - written when
# the booking ENDS. Look:

# %%
print(pd.crosstab(df["reservation_status"], df["is_canceled"]))

# %% [markdown]
# ## 4. A quiet leak: parking
#
# Not perfect alone, but still written after the booking - at arrival.

# %%
park = (df["required_car_parking_spaces"] > 0).values
print(f"asked for parking: {park.sum():,} bookings, {y[park].mean():.1%} cancelled")
print(f"no parking:        {(~park).sum():,} bookings, {y[~park].mean():.1%} cancelled")

# %% [markdown]
# A guest who cancelled never arrived, so never asked for parking. 0% is impossible in
# real life - it is a sign of a leak. Your `AFTER_BOOKING` list removes 5 such columns.
#
# **Try:** compute `column_score` for `booking_changes`. Why is it a leak even if the score is low?
