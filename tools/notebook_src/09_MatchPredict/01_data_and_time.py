# %% [markdown]
# # 01 · The matches and the arrow of time
#
# **Read first:** `01_theory/01_data_and_time.md`

# %%
import sys

sys.path.insert(0, "../solution")
from collections import Counter

import matplotlib.pyplot as plt
import numpy as np

import config
from ml.matches import kind, load_matches, split_years

matches, errors = load_matches(config.MATCHES_CSV, config.RENAMES)
print(len(matches), "matches,", len(errors), "bad rows")
print("first:", matches[0])
print("last: ", matches[-1])

# %% [markdown]
# ## Old names
#
# `config.RENAMES` merges the old states into today's team. Try it without the table:

# %%
raw, _ = load_matches(config.MATCHES_CSV, {})
for old in config.RENAMES:
    print(f"{old:24s} {sum(old in (m.home, m.away) for m in raw):4d} matches -> {config.RENAMES[old]}")

# %% [markdown]
# ## Kinds of matches and home advantage (1995 on)

# %%
used = [m for m in matches if m.year >= config.FIRST_YEAR]
for name in ["FIFA World Cup", "continental", "qualification", "Friendly", "other"]:
    part = [m.outcome for m in used if kind(m.tournament) == name and not m.neutral]
    shares = np.bincount(part, minlength=3) / len(part)
    print(f"{name:15s} at home  n={len(part):5d}  home {shares[0]:.1%}  draw {shares[1]:.1%}  away {shares[2]:.1%}")

# %% [markdown]
# ## Goal difference

# %%
diffs = Counter(max(-5, min(5, m.home_goals - m.away_goals)) for m in used)
plt.bar(range(-5, 6), [diffs[d] for d in range(-5, 6)])
plt.xlabel("home goals - away goals (cut at 5)")
plt.ylabel("matches")
plt.show()

# %% [markdown]
# ## The split by years

# %%
train, val, test = split_years(matches, config.FIRST_YEAR, config.TRAIN_END, config.VAL_END)
print("warm-up", len(matches) - len(train) - len(val) - len(test))
print("train  ", len(train), matches[train[0]].date, "..", matches[train[-1]].date)
print("val    ", len(val), matches[val[0]].date, "..", matches[val[-1]].date)
print("test   ", len(test), matches[test[0]].date, "..", matches[test[-1]].date)

# %% [markdown]
# ## The trap: saving d AFTER the update
#
# The right way saves `d` before the result moves the ratings. Below we do it the wrong way on
# purpose and train the same softmax. Watch the "accuracy".

# %%
from ml.elo import EloRater
from ml.evaluator import report
from ml.models import EloSoftmaxModel

y = np.array([m.outcome for m in matches])
right, wrong, r = [], [], EloRater(40, 100)
for m in matches:
    right.append(r.update(m))
    wrong.append(r.diff(m.home, m.away, m.neutral))   # after the update: the result is inside
right, wrong = np.array(right), np.array(wrong)
for name, d in [("before the update (right)", right), ("after the update (WRONG)", wrong)]:
    model = EloSoftmaxModel(1.0, 3000, 50).fit(d[train], y[train], d[val], y[val])
    print(name, {k: round(v, 3) for k, v in report(model.predict_proba(d[test]), y[test]).items()})

# %% [markdown]
# The wrong way "wins" by a lot - and it is useless: before a real match you do not know its
# result. **Try:** change K to 80 in the cell above. The leak gets even bigger. Why?
