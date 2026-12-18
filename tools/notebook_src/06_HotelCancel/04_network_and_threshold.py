# %% [markdown]
# # 04 · A small network, early stopping and the threshold by cost
#
# **Read first:** `01_theory/05_network.md` and `06_metrics_threshold.md`

# %%
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

sys.path.insert(0, "../solution")
from ml.evaluator import auc, confusion  # noqa: E402
from ml.pipeline import prepare  # noqa: E402

CSV = Path("../solution/data/hotel_bookings.csv")
if not CSV.exists():
    CSV = Path("../solution/data/sample_bookings.csv")
enc, (tr, ytr), (va, yva), (te, yte) = prepare(CSV)
X, Xv, Xt = enc.transform(tr), enc.transform(va), enc.transform(te)

# %% [markdown]
# ## 1. Forward and backward for 98 -> 32 -> 1

# %%
def sigmoid(z):
    return 1 / (1 + np.exp(-np.clip(z, -30, 30)))


rng = np.random.default_rng(0)
H, LR, LAM = 32, 0.02, 1e-4
W1 = rng.normal(0, np.sqrt(2 / X.shape[1]), (X.shape[1], H))
b1, w2, b2 = np.zeros(H), rng.normal(0, np.sqrt(1 / H), H), 0.0


def forward(X):
    h = np.maximum(0, X @ W1 + b1)
    return h, sigmoid(h @ w2 + b2)


def val_loss():
    p = np.clip(forward(Xv)[1], 1e-12, 1 - 1e-12)
    return -np.mean(yva * np.log(p) + (1 - yva) * np.log(1 - p))

# %% [markdown]
# ## 2. Train with early stopping (patience 8)

# %%
best, best_epoch, wait, curve = -1, 0, 0, []
for epoch in range(1, 41):
    order = rng.permutation(len(ytr))
    for i in range(0, len(order), 128):
        idx = order[i:i + 128]
        h, p = forward(X[idx])
        e = (p - ytr[idx]) / len(idx)
        dh = np.outer(e, w2) * (h > 0)
        w2 -= LR * (h.T @ e + LAM * w2)
        b2 -= LR * e.sum()
        W1 -= LR * (X[idx].T @ dh + LAM * W1)
        b1 -= LR * dh.sum(axis=0)
    a = auc(yva, forward(Xv)[1])
    curve.append((val_loss(), a))
    if a > best:
        best, best_epoch, wait, saved = a, epoch, 0, (W1.copy(), b1.copy(), w2.copy(), b2)
    else:
        wait += 1
        if wait == 8:
            break
print(f"stopped at epoch {epoch}, best epoch {best_epoch}, val AUC {best:.3f}")
W1, b1, w2, b2 = saved
fig, ax = plt.subplots(1, 2, figsize=(9, 3))
ax[0].plot([c[0] for c in curve])
ax[0].set_title("validation loss")
ax[1].plot([c[1] for c in curve])
ax[1].set_title("validation AUC")
plt.show()
pt = forward(Xt)[1]
print(f"test AUC {auc(yte, pt):.3f}")

# %% [markdown]
# ## 3. Which threshold is cheapest? Empty room 100 €, guest without a room 300 €

# %%
pv = forward(Xv)[1]
ts = np.round(np.arange(0.01, 1.0, 0.01), 2)
costs = []
for t in ts:
    tp, fp, fn, tn = confusion(yva, pv, t)
    costs.append(fn * 100 + fp * 300)
best_t = ts[int(np.argmin(costs))]
plt.plot(ts, np.array(costs) / 1000)
plt.axvline(best_t, ls=":", color="grey")
plt.xlabel("threshold")
plt.ylabel("thousand €")
plt.show()
for t in (0.5, best_t):
    tp, fp, fn, tn = confusion(yte, pt, t)
    print(f"t={t}: caught {tp:,} cancellations, {fp:,} false alarms, missed {fn:,}")

# %% [markdown]
# **Try:** make the false alarm cost 100 € too. Where does the best threshold go?
