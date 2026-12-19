# %% [markdown]
# # 04 · Tuning K and H, and a World Cup 10,000 times
#
# **Read first:** `01_theory/05_tuning.md` and `06_monte_carlo.md`

# %%
import sys

sys.path.insert(0, "../solution")
import json
import time

import matplotlib.pyplot as plt
import numpy as np

import config
from ml.pipeline import Data, train_model
from ml.simulator import TournamentSimulator
from ml.tuning import gaps, val_loss

data = Data(config)
y, tr, va = data.y, data.train, data.val

# %% [markdown]
# ## A small grid (the full one is in `evaluate.py`)

# %%
start = time.time()
for h in (0, 100):
    losses = [val_loss(gaps(data.matches, k, h, 1500), y, tr, va, 1.0, config) for k in (20, 40, 80)]
    plt.plot([20, 40, 80], losses, "o-", label=f"H = {h}")
    print("H", h, [round(x, 4) for x in losses])
plt.xlabel("K")
plt.ylabel("validation log loss")
plt.legend()
plt.show()
print(f"{time.time() - start:.0f} s")

# %% [markdown]
# ## The World Cup 2022 with the ratings of 19 November 2022

# %%
before = Data(config, until="2022-11-20")
rater, model, _ = train_model(before, 40, 100, None, 1.0, config)
groups = json.loads((config.ROOT / "data" / "worldcup_2022.json").read_text(encoding="utf-8"))["groups"]
sim = TournamentSimulator(lambda h, a: model.predict_proba([rater.diff(h, a, True)])[0], groups)
start = time.time()
chances = sim.run(10_000, seed=42)
print(f"{time.time() - start:.1f} s")
for team, c in list(chances.items())[:8]:
    print(f"{team:12s} {c:.1%}")

# %% [markdown]
# ## How sure is the number? Run it with different seeds

# %%
for runs in (500, 2000, 10_000):
    values = [sim.run(runs, seed=s)["Argentina"] for s in range(5)]
    print(f"{runs:6d} runs: Argentina", [f"{v:.1%}" for v in values],
          f" expected spread ±{2 * np.sqrt(0.24 * 0.76 / runs):.1%}")

# %% [markdown]
# **Try:** make Qatar play at home in every group match (hint: `rater.diff(h, a, False)` when
# `h == "Qatar"`). How much does home advantage change its chances?
