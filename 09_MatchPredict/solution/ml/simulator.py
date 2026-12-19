"""Monte Carlo: play a whole tournament thousands of times with the model's probabilities."""
from abc import ABC, abstractmethod

import numpy as np


class Stage(ABC):
    """Template Method: every stage makes fixtures, plays them, and says who goes on."""

    def play(self, teams, sim, rng):
        results = [(h, a, sim.play(h, a, rng, self.knockout)) for h, a in self.fixtures(teams)]
        return self.advance(teams, results, rng)

    @abstractmethod
    def fixtures(self, teams):
        ...

    @abstractmethod
    def advance(self, teams, results, rng):
        ...


class GroupStage(Stage):
    """Every group plays everyone once: 3 points a win, 1 a draw; the top 2 go on."""
    knockout = False

    def __init__(self, groups):
        self.groups = groups

    def fixtures(self, teams):
        return [(g[i], g[j]) for g in self.groups for i in range(len(g)) for j in range(i + 1, len(g))]

    def advance(self, teams, results, rng):
        points = {t: 0 for g in self.groups for t in g}
        for h, a, outcome in results:
            points[h] += (3, 1, 0)[outcome]
            points[a] += (0, 1, 3)[outcome]
        # no goals are simulated, so a tie on points is decided by drawing lots
        tables = [sorted(g, key=lambda t: (-points[t], rng.random())) for g in self.groups]
        order = []
        for i in range(0, len(tables), 2):      # winner of A against second of B, and the other way
            a, b = tables[i], tables[i + 1]
            order += [a[0], b[1], b[0], a[1]]
        return order


class KnockoutStage(Stage):
    """Pairs in order: 1 vs 2, 3 vs 4 ... A draw goes to penalties: 50 / 50."""
    knockout = True

    def fixtures(self, teams):
        return [(teams[i], teams[i + 1]) for i in range(0, len(teams), 2)]

    def advance(self, teams, results, rng):
        return [h if outcome == 0 else a for h, a, outcome in results]


def check_groups(groups):
    """2, 4, 8 or 16 groups of 4 different team names."""
    if not isinstance(groups, list) or len(groups) not in (2, 4, 8, 16):
        raise ValueError("2, 4, 8 or 16 groups")
    if any(not isinstance(g, list) or len(g) != 4 or not all(isinstance(t, str) for t in g) for g in groups):
        raise ValueError("every group is 4 team names")
    if len({t for g in groups for t in g}) != 4 * len(groups):
        raise ValueError("every team only once")


class TournamentSimulator:
    def __init__(self, predict, groups):
        self.predict = predict      # (home, away) -> (p_home, p_draw, p_away), neutral ground
        self.groups = groups
        self.cache = {}
        check_groups(groups)

    def play(self, home, away, rng, knockout):
        if (home, away) not in self.cache:
            self.cache[(home, away)] = np.cumsum(self.predict(home, away))
        outcome = int(np.searchsorted(self.cache[(home, away)], rng.random() * self.cache[(home, away)][-1]))
        if knockout and outcome == 1:
            outcome = 0 if rng.random() < 0.5 else 2
        return outcome

    def run(self, runs, seed=0):
        rng = np.random.default_rng(seed)
        wins = {t: 0 for g in self.groups for t in g}
        for _ in range(runs):
            teams = GroupStage(self.groups).play(None, self, rng)
            while len(teams) > 1:
                teams = KnockoutStage().play(teams, self, rng)
            wins[teams[0]] += 1
        return {t: w / runs for t, w in sorted(wins.items(), key=lambda kv: -kv[1])}
