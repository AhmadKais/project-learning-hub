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
        raise NotImplementedError("stage 5")

    def advance(self, teams, results, rng):
        raise NotImplementedError("stage 5")


class KnockoutStage(Stage):
    """Pairs in order: 1 vs 2, 3 vs 4 ... A draw goes to penalties: 50 / 50."""
    knockout = True

    def fixtures(self, teams):
        return [(teams[i], teams[i + 1]) for i in range(0, len(teams), 2)]

    def advance(self, teams, results, rng):
        raise NotImplementedError("stage 5")


def check_groups(groups):
    """2, 4, 8 or 16 groups of 4 different team names."""
    raise NotImplementedError("stage 5")


class TournamentSimulator:
    def __init__(self, predict, groups):
        self.predict = predict      # (home, away) -> (p_home, p_draw, p_away), neutral ground
        self.groups = groups
        self.cache = {}
        check_groups(groups)

    def play(self, home, away, rng, knockout):
        raise NotImplementedError("stage 5")

    def run(self, runs, seed=0):
        raise NotImplementedError("stage 5")
