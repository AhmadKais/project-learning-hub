"""Elo ratings. The update R += K (S - E) is one step of gradient descent on the logistic loss."""
import math

from ml.matches import kind


def expected(d):
    """The expected score of the home team when it is d points stronger."""
    raise NotImplementedError("stage 2")


def score(match):
    return {0: 1.0, 1: 0.5, 2: 0.0}[match.outcome]


class EloRater:
    def __init__(self, k=40, h=100, start=1500, importance=None):
        self.k, self.h, self.start = k, h, start
        self.importance = importance          # None: the same K for every match
        self.ratings = {}

    def rating(self, team):
        return self.ratings.get(team, self.start)

    def diff(self, home, away, neutral):
        raise NotImplementedError("stage 2")

    def k_of(self, match):
        raise NotImplementedError("stage 2")

    def update(self, match):
        """Rate one played match. Returns d from BEFORE the result was known."""
        raise NotImplementedError("stage 2")

    def run(self, matches, history=None):
        """All the matches in time order. d[i] uses only the matches before match i."""
        raise NotImplementedError("stage 2")

    def top(self, n=10):
        return sorted(self.ratings.items(), key=lambda kv: -kv[1])[:n]


def logistic_loss(d, s):
    """The loss whose gradient step is the Elo update (s = 1, 0.5 or 0)."""
    raise NotImplementedError("stage 2")
