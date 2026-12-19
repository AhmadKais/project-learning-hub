"""Machine B: probabilities for a match, and new results that move the ratings."""
import numpy as np

from ml.elo import EloRater
from ml.matches import Match
from ml.softmax import SoftmaxGD, features


class UnknownTeam(Exception):
    pass


class Predictor:
    def __init__(self, model):
        self.model = model
        self.version = model["model_version"]
        self.rater = EloRater(model["k"], model["h"], model["start"], model["importance"])
        self.rater.ratings = dict(model["ratings"])
        self.net = SoftmaxGD()
        self.net.set_weights((np.array(model["W"]), np.array(model["b"])))

    def check(self, team):
        if team not in self.rater.ratings:
            raise UnknownTeam(f"unknown team: {team}")

    def probabilities(self, home, away, neutral=True):
        self.check(home)
        self.check(away)
        d = self.rater.diff(home, away, neutral)
        return [float(p) for p in self.net.forward(features([d]))[0]]

    def predict(self, home, away, neutral):
        p = self.probabilities(home, away, neutral)
        return {"home_win": round(p[0], 3), "draw": round(p[1], 3), "away_win": round(p[2], 3),
                "elo": {home: round(self.rater.rating(home)), away: round(self.rater.rating(away))},
                "model_version": self.version}

    def add_result(self, home, away, home_goals, away_goals, neutral, tournament="Friendly"):
        """A new match was played: the ratings learn from it (W and b only change in training)."""
        self.check(home)
        self.check(away)
        self.rater.update(Match("", home, away, home_goals, away_goals, tournament, neutral))
        return {home: round(self.rater.rating(home)), away: round(self.rater.rating(away))}

    def top(self, n):
        return [[t, round(r)] for t, r in self.rater.top(n)]
