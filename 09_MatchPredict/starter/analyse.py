"""Stage 1: look at the data before any model.  python analyse.py  ->  reports/analysis.md"""
from collections import Counter

import numpy as np
from matplotlib.figure import Figure

import config
from ml.charts import save, table
from ml.matches import kind
from ml.pipeline import Data

config.REPORTS.mkdir(exist_ok=True)
data = Data(config)
m = data.matches
used = [x for x in m if x.year >= config.FIRST_YEAR]
lines = ["# MatchPredict - the data", "",
         f"- {len(m):,} matches {m[0].date} .. {m[-1].date}, {len(data.errors)} bad rows",
         f"- {len({t for x in m for t in (x.home, x.away)})} teams after merging old names "
         f"({len(config.RENAMES)} renames)",
         f"- used by the model (from {config.FIRST_YEAR}): {len(used):,}; train {len(data.train):,}, "
         f"validation {len(data.val):,}, test {len(data.test):,}", ""]

rows = []
for name in ["FIFA World Cup", "continental", "qualification", "Friendly", "other"]:
    part = [x for x in used if kind(x.tournament) == name]
    for neutral in (False, True):
        group = [x.outcome for x in part if x.neutral == neutral]
        if group:
            c = np.bincount(group, minlength=3) / len(group)
            rows.append([name, "neutral" if neutral else "home ground", len(group)] + [f"{v:.1%}" for v in c])
lines += ["## Results by match kind (1995 on)", "",
          table(["kind", "ground", "matches", "home win", "draw", "away win"], rows), ""]

y = data.y[data.train]
lines += [f"Always guessing 'home win' is right {np.mean(y == 0):.1%} of the time in the training years.", ""]

diffs = Counter(max(-5, min(5, x.home_goals - x.away_goals)) for x in used)
lines += ["## Goal difference (home - away, cut at 5)", "",
          table(["difference"] + [str(d) for d in range(-5, 6)],
                [["share"] + [f"{diffs[d] / len(used):.1%}" for d in range(-5, 6)]]), ""]
fig = Figure(figsize=(6, 3))
ax = fig.add_subplot()
ax.bar(range(-5, 6), [diffs[d] for d in range(-5, 6)], color="#3a6ea5")
ax.set_xlabel("home goals - away goals")
ax.set_ylabel("matches")
save(fig, config.REPORTS / "goal_difference.png")

per_year = Counter(x.year for x in m)
fig = Figure(figsize=(6, 3))
ax = fig.add_subplot()
ax.plot(sorted(per_year), [per_year[k] for k in sorted(per_year)])
ax.set_ylabel("matches a year")
save(fig, config.REPORTS / "matches_per_year.png")

few = sum(1 for t in {t for x in used for t in (x.home, x.away)}
          if sum(1 for x in used if t in (x.home, x.away)) < 30)
lines += [f"Teams with fewer than 30 matches since {config.FIRST_YEAR}: {few} - their ratings are less sure.", "",
          "![](goal_difference.png) ![](matches_per_year.png)"]
(config.REPORTS / "analysis.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
print("\n".join(lines))
