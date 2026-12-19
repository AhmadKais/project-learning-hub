# %% [markdown]
# # 04 · Strangers and things that are not faces
#
# **Read first:** `01_theory/06_unknown_and_not_a_face.md`

# %%
import sys

import matplotlib.pyplot as plt
import numpy as np

sys.path.insert(0, "../solution")
import config
from ml.pipeline import load_all, strangers

X, names = load_all(config)
s = strangers(X, names, config, 50, 1.0, 0.01)
known, unknown = np.array(s["pmax_known"]), np.array(s["pmax_strangers"])
print("validation strangers:", s["strangers_val"], " test strangers:", s["strangers_test"])
print(f"t_prob = {s['t_prob']:.3f}: known accepted {s['known_accepted']:.2f}, "
      f"strangers rejected {s['strangers_rejected']:.2f}")

# %%
bins = np.linspace(0, 1, 26)
plt.hist(known, bins, alpha=0.7, label="known people (test)")
plt.hist(unknown, bins, alpha=0.7, label="5 people never seen")
plt.axvline(s["t_prob"], color="black", linestyle="--")
plt.xlabel("highest softmax probability")
plt.legend()
plt.show()

# %% [markdown]
# ## The trade-off: every threshold is a point on this curve

# %%
ts = np.linspace(0, 1, 41)
plt.plot([(known >= t).mean() for t in ts], [(unknown < t).mean() for t in ts], "o-")
plt.scatter([s["known_accepted"]], [s["strangers_rejected"]], s=150, marker="*", color="red", zorder=3)
plt.xlabel("known accepted")
plt.ylabel("strangers rejected")
plt.show()

# %% [markdown]
# ## Not a face: the error alone misses the smooth ramps

# %%
from ml.bundle import Bundle

bundle = Bundle.load(config.BUNDLE_DIR)
rng = np.random.default_rng(3)
noise = rng.uniform(0, 1, (40, 4096))
ramps = np.array([np.tile(np.linspace(0, 1, 64), (64, 1)).ravel()] * 20)
for name, rows in (("faces", X[:80]), ("noise", noise), ("ramps", ramps)):
    plt.hist(np.log10(bundle.pca.recon_error(rows)), bins=30, alpha=0.7, label=name)
plt.axvline(np.log10(bundle.rule.t_face), color="black", linestyle="--")
plt.xlabel("log10 reconstruction error")
plt.legend()
plt.show()
