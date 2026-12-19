# %% [markdown]
# # 02 · Elo, by hand and on 50,000 matches
#
# **Read first:** `01_theory/02_elo.md`

# %%
import sys

sys.path.insert(0, "../solution")
import math

import matplotlib.pyplot as plt
import numpy as np

import config
from ml.elo import EloRater, expected, logistic_loss
from ml.matches import Match, load_matches

# %% [markdown]
# ## The expected score

# %%
d = np.linspace(-800, 800, 200)
plt.plot(d, [expected(x) for x in d])
plt.axvline(100, color="gray", linestyle="--", label="H = 100 (equal teams, at home)")
plt.xlabel("d = R_home - R_away + H")
plt.ylabel("E")
plt.legend()
plt.show()
print("E(0) =", expected(0), " E(100) =", round(expected(100), 4), " E(400) =", round(expected(400), 4))

# %% [markdown]
# ## The 5 matches of the chapter

# %%
games = [("A", "B", 2, 1, False), ("B", "C", 0, 0, False), ("C", "A", 1, 3, True),
         ("A", "C", 0, 0, False), ("B", "A", 1, 0, True)]
r = EloRater(k=40, h=100)
for h, a, hg, ag, neutral in games:
    m = Match("", h, a, hg, ag, "Friendly", neutral)
    d = r.update(m)
    print(f"{h}-{a} {hg}:{ag}  d={d:8.3f}  E={expected(d):.5f}  ->", {t: round(v, 3) for t, v in r.ratings.items()})
print("sum:", round(sum(r.ratings.values()), 6))

# %% [markdown]
# ## Elo is a gradient step
#
# The numeric derivative of the logistic loss against the formula `-(ln 10 / 400)(S - E)`:

# %%
for d, s in [(120, 1.0), (-50, 0.5), (300, 0.0)]:
    eps = 1e-4
    numeric = (logistic_loss(d + eps, s) - logistic_loss(d - eps, s)) / (2 * eps)
    print(d, s, round(numeric, 8), round(-(math.log(10) / 400) * (s - expected(d)), 8))
print("K = 40 is a learning rate of", round(40 * 400 / math.log(10)))

# %% [markdown]
# ## K on real teams
#
# The same history with K = 20 and K = 80. Which line jumps more?

# %%
matches, _ = load_matches(config.MATCHES_CSV, config.RENAMES)
for k in (20, 80):
    history = []
    EloRater(k, 100).run(matches, history)
    rows = [(date, rating) for team, date, rating in history if team == "Israel" and date >= "2000"]
    plt.plot([int(d[:4]) + int(d[5:7]) / 12 for d, _ in rows], [x for _, x in rows], label=f"K = {k}")
plt.title("Israel")
plt.legend()
plt.show()

# %% [markdown]
# ## Today's top 10 (K = 40, H = 100)

# %%
r = EloRater(40, 100)
r.run(matches)
for i, (team, rating) in enumerate(r.top(10), 1):
    print(f"{i:2d}. {team:15s} {rating:.0f}")
print("Israel:", round(r.rating("Israel")))

# %% [markdown]
# **Try:** H = 0. Which teams move up, and why?
