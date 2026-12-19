"""Lesson 36 - Monte Carlo: darts for pi, drawing an outcome, a whole World Cup 10,000 times, how many runs are enough."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "_viz"))
import numpy as np
from common import *  # noqa: F401,F403

sys.path.insert(0, str(HUB / "09_MatchPredict" / "solution"))
import config as mp                                # Dani's settings  # noqa: E402
from ml.elo import EloRater                        # Dani's real code  # noqa: E402
from ml.matches import load_matches                # noqa: E402
from ml.simulator import GroupStage, KnockoutStage, TournamentSimulator  # noqa: E402
from ml.softmax import features, softmax           # noqa: E402

L = Lesson(__file__)
W = np.array([[1.472, 0.027, -1.499], [0.174, -0.254, 0.08]])     # Dani's softmax, from reports/results.md
B = np.array([0.084, -0.077, -0.007])


def world_cup_2022():
    """The 32 teams with the ratings from the day before the tournament."""
    matches, _ = load_matches(data("09_MatchPredict", "results.csv"), mp.RENAMES)
    rater = EloRater(40, 100, 1500)
    rater.run([m for m in matches if m.date < "2022-11-20"])
    groups = json.loads(data("09_MatchPredict", "worldcup_2022.json").read_text(encoding="utf-8"))["groups"]
    return TournamentSimulator(lambda h, a: softmax(features([rater.diff(h, a, True)]) @ W + B)[0], groups)


# ---------------------------------------------------------------- 1. darts: pi from random points
if L.wanted("pi_darts"):
    rng = np.random.default_rng(1)
    pts = rng.random((2000, 2)) * 2 - 1
    inside = (pts ** 2).sum(axis=1) <= 1
    steps = [10, 30, 100, 300, 1000, 2000]
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(13, 6))

    def draw(i):
        n = steps[i]
        a1.clear()
        a2.clear()
        a1.scatter(*pts[:n][inside[:n]].T, s=8, color=BLUE)
        a1.scatter(*pts[:n][~inside[:n]].T, s=8, color=ORANGE)
        a1.add_patch(plt.Circle((0, 0), 1, fill=False, color=INK2, lw=2))
        a1.set_xlim(-1, 1)
        a1.set_ylim(-1, 1)
        a1.set_aspect("equal")
        a1.set_title(f"{n} darts: {inside[:n].sum()} inside the circle")
        est = 4 * np.cumsum(inside) / np.arange(1, len(pts) + 1)
        a2.plot(range(1, n + 1), est[:n], color=BLUE)
        a2.axhline(np.pi, color=GREEN, ls="--", label="π = 3.1416")
        a2.set_xscale("log")
        a2.set_xlim(1, 2000)
        a2.set_ylim(2, 4.2)
        a2.set_xlabel("darts thrown")
        a2.set_title(f"estimate = 4 × inside / thrown = {est[n - 1]:.3f}")
        a2.legend(loc="lower right")
    L.animate(fig, draw, len(steps), "pi_darts", fps=1)

# ---------------------------------------------------------------- 2. drawing one result from three probabilities
if L.wanted("draw_outcome"):
    p = [0.707, 0.193, 0.100]
    edges = np.cumsum(p)
    rng = np.random.default_rng(3)
    u = rng.random(12)
    fig, ax = plt.subplots(figsize=(13, 3.8))
    left = 0
    for share, name, col in zip(p, ["Brazil wins", "draw", "Serbia wins"], [GREEN, YELLOW, RED]):
        ax.barh(0, share, left=left, color=col, height=0.5)
        ax.text(left + share / 2, 0, f"{name}\n{share:.3f}", ha="center", va="center", fontsize=12, color="white")
        left += share
    for x in u:
        ax.annotate("", (x, 0.27), (x, 0.6), arrowprops=dict(arrowstyle="-|>", color=INK2))
    ax.set_xlim(0, 1)
    ax.set_ylim(-0.4, 0.7)
    ax.set_yticks([])
    ax.set_xlabel("a random number between 0 and 1 (np.cumsum → searchsorted)")
    counts = np.bincount(np.searchsorted(edges, u), minlength=3)
    ax.set_title(f"12 random numbers → {counts[0]} Brazil wins, {counts[1]} draws, {counts[2]} Serbia wins")
    L.save(fig, "draw_outcome")

# ---------------------------------------------------------------- 3. how the estimate settles with more runs
if L.wanted("convergence"):
    sim = world_cup_2022()
    fig, ax = plt.subplots(figsize=(13, 6))
    n = np.arange(1, 5001)
    for seed, col in zip(range(4), SERIES):
        rng = np.random.default_rng(seed)
        wins = []
        for _ in range(len(n)):                  # the same loop as TournamentSimulator.run, one title at a time
            teams = GroupStage(sim.groups).play(None, sim, rng)
            while len(teams) > 1:
                teams = KnockoutStage().play(teams, sim, rng)
            wins.append(teams[0] == "Brazil")
        ax.plot(n, np.cumsum(wins) / n, color=col, lw=1.4, label=f"seed {seed}")
    p = 0.259
    se = np.sqrt(p * (1 - p) / n)
    ax.fill_between(n, p - 2 * se, p + 2 * se, color=GRID, label="p ± 2·√(p(1−p)/n)")
    ax.set_xscale("log")
    ax.set_ylim(0, 0.6)
    ax.set_xlabel("tournaments played")
    ax.set_ylabel("Brazil's share of titles so far")
    ax.legend(loc="upper right", ncol=2)
    ax.set_title("Four different seeds: wild at the start, then inside the grey funnel (95 % of the time)")
    L.save(fig, "convergence")

# ---------------------------------------------------------------- 4. the result: chances to win, with their error bars
if L.wanted("chances"):
    sim = world_cup_2022()
    runs = 10_000
    chances = sim.run(runs, 42)
    top = list(chances.items())[:10]
    fig, ax = plt.subplots(figsize=(12, 5.5))
    names, ps = zip(*top)
    err = [2 * np.sqrt(p * (1 - p) / runs) for p in ps]
    ax.barh(names[::-1], ps[::-1], xerr=err[::-1], color=[ORANGE if t == "Argentina" else BLUE for t in names[::-1]],
            capsize=4)
    for i, p in enumerate(ps[::-1]):
        ax.text(p + 0.012, i, f"{p:.1%}", va="center", fontsize=11)
    ax.set_xlabel("chance to win the World Cup 2022 (10,000 runs, ± 2 standard errors)")
    ax.set_title("Ratings from the day before the tournament. Argentina (orange) won it")
    L.save(fig, "chances")
