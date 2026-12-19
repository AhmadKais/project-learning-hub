"""Lesson 35 - Elo ratings: the expected score, one update, ratings over time, the choice of K, three outcomes."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "_viz"))
import numpy as np
from common import *  # noqa: F401,F403

sys.path.insert(0, str(HUB / "09_MatchPredict" / "solution"))
import config as mp                               # Dani's settings  # noqa: E402
from ml.elo import EloRater, expected             # Dani's real code  # noqa: E402
from ml.matches import load_matches               # noqa: E402
from ml.softmax import features, softmax          # noqa: E402

L = Lesson(__file__)
matches, _ = load_matches(data("09_MatchPredict", "results.csv"), mp.RENAMES)
print(f"  {len(matches):,} matches, {matches[0].date} to {matches[-1].date}")

# ---------------------------------------------------------------- 1. the expected score
if L.wanted("expected_curve"):
    d = np.linspace(-800, 800, 400)
    fig, ax = plt.subplots(figsize=(12, 5.5))
    ax.plot(d, expected(d), color=BLUE)
    for x, note in [(0, "equal: 0.50"), (100, "+100 (home): 0.64"), (400, "+400: 0.91"), (-106, "Israel v Norway: 0.35")]:
        ax.scatter([x], [expected(x)], s=80, color=ORANGE, zorder=3)
        ax.annotate(note, (x, expected(x)), (x + 40, expected(x) - 0.08), fontsize=12)
    ax.set_xlabel("d = home rating − away rating (+100 at home)")
    ax.set_ylabel("expected score of the home team")
    ax.set_title("E = 1 / (1 + 10^(−d/400)): 400 points stronger → 10 to 1")
    L.save(fig, "expected_curve")

# ---------------------------------------------------------------- 2. one match, three possible updates
if L.wanted("one_update"):
    e = expected(1699 - 1905 + 100)
    fig, ax = plt.subplots(figsize=(11, 5))
    results = [("Israel wins (S = 1)", 1.0), ("draw (S = 0.5)", 0.5), ("Norway wins (S = 0)", 0.0)]
    changes = [40 * (s - e) for _, s in results]
    ax.barh([r for r, _ in results], changes, color=[GREEN, YELLOW, RED])
    for i, c in enumerate(changes):
        ax.text(c + (1 if c > 0 else -1), i, f"{c:+.1f}", va="center", ha="left" if c > 0 else "right", fontsize=13)
    ax.axvline(0, color=INK2, lw=1)
    ax.set_xlim(-25, 35)
    ax.set_xlabel("change to Israel's rating (Norway gets the opposite)")
    ax.set_title(f"Israel 1699 v Norway 1905 in Israel: E = {e:.3f}, K = 40 → change = 40 × (S − E)")
    L.save(fig, "one_update")

# ---------------------------------------------------------------- 3. ratings over time
if L.wanted("ratings_time"):
    rater, history = EloRater(40, 100, 1500), []
    rater.run(matches, history)
    teams = ["Spain", "Argentina", "Brazil", "Germany", "Israel"]
    fig, ax = plt.subplots(figsize=(13, 6))
    for team, col in zip(teams, SERIES):
        pts = [(int(dt[:4]) + int(dt[5:7]) / 12, r) for t, dt, r in history if t == team and dt >= "1990"]
        ax.plot(*zip(*pts), color=col, lw=1.6, label=f"{team} (today {rater.rating(team):.0f})")
    ax.legend(loc="lower left", ncol=3)
    ax.set_ylabel("Elo rating")
    ax.set_title("Every team starts at 1500 in 1872; one update per match since (K = 40, H = 100)")
    L.save(fig, "ratings_time")

# ---------------------------------------------------------------- 4. the choice of K: slow and smooth, or fast and nervous
if L.wanted("k_effect"):
    fig, ax = plt.subplots(figsize=(13, 5.5))
    for k, col in [(10, AQUA), (40, BLUE), (120, RED)]:
        rater, history = EloRater(k, 100, 1500), []
        rater.run(matches, history)
        pts = [(int(dt[:4]) + int(dt[5:7]) / 12, r) for t, dt, r in history if t == "Israel" and dt >= "2005"]
        ax.plot(*zip(*pts), color=col, lw=1.6, label=f"K = {k}")
    ax.legend()
    ax.set_ylabel("Israel's rating")
    ax.set_title("Small K: slow to notice real change.  Big K: jumps after every match.  Dani chose K = 40 on validation")
    L.save(fig, "k_effect")

# ---------------------------------------------------------------- 5. three outcomes from one gap (Dani's trained softmax)
if L.wanted("three_outcomes"):
    W = np.array([[1.472, 0.027, -1.499], [0.174, -0.254, 0.08]])     # from reports/results.md
    b = np.array([0.084, -0.077, -0.007])
    d = np.linspace(-600, 600, 300)
    p = softmax(features(d) @ W + b)
    fig, ax = plt.subplots(figsize=(12, 5.5))
    for i, (name, col) in enumerate([("home win", GREEN), ("draw", YELLOW), ("away win", RED)]):
        ax.plot(d, p[:, i], color=col, label=name)
    ax.plot(d, expected(d), color=MUTED, ls="--", lw=1.5, label="Elo's E (one number)")
    ax.legend()
    ax.set_xlabel("d (rating gap, with the home bonus)")
    ax.set_ylabel("probability")
    ax.set_title("Elo gives one number; Dani's softmax turns the gap into three - draws peak when d is near 0")
    L.save(fig, "three_outcomes")
