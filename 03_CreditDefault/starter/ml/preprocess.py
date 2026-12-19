"""The same feature code in training and in the server: signed log, one-hot, trend, scaling."""
import numpy as np


def signed_log(x):
    """sign(x) * log(1 + |x|): keeps credits (negative bills) negative and shrinks huge sums."""
    raise NotImplementedError("stage 2")


class Preprocessor:
    def __init__(self, cfg, trend=False, sensitive=True):
        self.fields = cfg.FIELDS
        self.cfg = cfg
        self.trend, self.sensitive = trend, sensitive
        self.mean = self.std = None

    def col(self, X, name):
        return X[:, self.fields.index(name)]

    def raw_features(self, X):
        """Every customer as (names, columns) before scaling."""
        raise NotImplementedError("stage 2")

    def fit(self, X):
        """The mean and the std come from the training customers ONLY."""
        raise NotImplementedError("stage 2")

    def transform(self, X):
        raise NotImplementedError("stage 2")

    def to_dict(self):
        return {"trend": self.trend, "sensitive": self.sensitive, "names": self.names,
                "mean": self.mean.tolist(), "std": self.std.tolist()}

    @classmethod
    def from_dict(cls, d, cfg):
        p = cls(cfg, d["trend"], d["sensitive"])
        p.names, p.mean, p.std = d["names"], np.array(d["mean"]), np.array(d["std"])
        return p


def split(n, parts, seed):
    """Shuffle the row numbers once and cut them 70 / 15 / 15."""
    raise NotImplementedError("stage 2")
