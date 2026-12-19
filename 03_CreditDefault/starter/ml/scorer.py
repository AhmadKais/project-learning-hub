"""Machine B: check a customer's 23 fields, give the risk, the level and three reasons."""
import numpy as np

from ml.explainer import Explainer
from ml.loader import check_customer, clean_codes
from ml.models import LogisticGD, SmallMLP
from ml.preprocess import Preprocessor


class BadCustomer(Exception):
    def __init__(self, message, field=None):
        super().__init__(message)
        self.field = field


class ScoringService:
    def __init__(self, model, cfg):
        self.cfg, self.version = cfg, model["model_version"]
        self.threshold, self.main = model["threshold"], model["main"]
        self.pre = Preprocessor.from_dict(model["preprocessor"], cfg)
        n = len(self.pre.names)
        self.logistic = LogisticGD(n)
        self.logistic.set_params(model["logistic"])
        self.network = SmallMLP(n, len(model["network"]["b1"]))
        self.network.set_params(model["network"])
        self.explainer = Explainer(self.logistic, self.pre, cfg)

    def check(self, customer):
        """Every field must be there, a whole number, and in its range. Returns the row."""
        raise NotImplementedError("stage 6a")

    def risks(self, rows):
        """The main model's P(default) for many rows at once."""
        Z = self.pre.transform(np.array(rows, dtype=float))
        model = self.network if self.main == "network" else self.logistic
        return model.predict_proba(Z)

    def score(self, customer):
        raise NotImplementedError("stage 6a")
