"""Elo ratings. The update R += K (S - E) is one step of gradient descent on the logistic loss."""
import math

from ml.matches import kind


def expected(d):
    """The expected score of the home team when it is d points stronger."""
    return 1 / (1 + 10 ** (-d / 400))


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
        return self.rating(home) - self.rating(away) + (0 if neutral else self.h)

    def k_of(self, match):
        if self.importance is None:
            return self.k
        return self.k * self.importance[kind(match.tournament)]

    def update(self, match):
        """Rate one played match. Returns d from BEFORE the result was known."""
        d = self.diff(match.home, match.away, match.neutral)
        change = self.k_of(match) * (score(match) - expected(d))
        self.ratings[match.home] = self.rating(match.home) + change
        self.ratings[match.away] = self.rating(match.away) - change
        return d

    def run(self, matches, history=None):
        """All the matches in time order. d[i] uses only the matches before match i."""
        ds = []
        for m in matches:
            ds.append(self.update(m))
            if history is not None:
                history.append((m.home, m.date, self.ratings[m.home]))     # the order of the ratings table
                history.append((m.away, m.date, self.ratings[m.away]))
        return ds

    def top(self, n=10):
        return sorted(self.ratings.items(), key=lambda kv: -kv[1])[:n]


def logistic_loss(d, s):
    """The loss whose gradient step is the Elo update (s = 1, 0.5 or 0)."""
    e = expected(d)
    return -(s * math.log(e) + (1 - s) * math.log(1 - e))
