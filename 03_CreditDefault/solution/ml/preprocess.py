"""The same feature code in training and in the server: signed log, one-hot, trend, scaling."""
import numpy as np


def signed_log(x):
    """sign(x) * log(1 + |x|): keeps credits (negative bills) negative and shrinks huge sums."""
    return np.sign(x) * np.log1p(np.abs(x))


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
        cfg, cols, names = self.cfg, [], []
        for name in cfg.AMOUNT_COLS:
            cols.append(signed_log(self.col(X, name)))
            names.append(name)
        for name in cfg.PAY_COLS:
            cols.append(self.col(X, name))
            names.append(name)
        for code, word in list(cfg.EDUCATION.items()) + [(0, "other")]:
            cols.append((self.col(X, "EDUCATION") == code).astype(float))
            names.append(f"EDUCATION={word}")
        if self.sensitive:
            cols += [self.col(X, "SEX") == 2, self.col(X, "AGE")]
            names += ["SEX=female", "AGE"]
            for code, word in list(cfg.MARRIAGE.items()) + [(0, "other")]:
                cols.append(self.col(X, "MARRIAGE") == code)
                names.append(f"MARRIAGE={word}")
        if self.trend:
            pay = np.column_stack([self.col(X, c) for c in cfg.PAY_COLS])
            limit = np.maximum(self.col(X, "LIMIT_BAL"), 1)
            cols += [pay[:, 0] - pay[:, 1:].mean(axis=1), (pay > 0).sum(axis=1), self.col(X, "BILL_AMT1") / limit]
            names += ["delay_trend", "months_late", "bill_to_limit"]
        return names, np.column_stack(cols).astype(float)

    def fit(self, X):
        """The mean and the std come from the training customers ONLY."""
        self.names, F = self.raw_features(X)
        self.mean, self.std = F.mean(axis=0), F.std(axis=0)
        self.std[self.std == 0] = 1.0
        return self

    def transform(self, X):
        return (self.raw_features(X)[1] - self.mean) / self.std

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
    rows = np.random.default_rng(seed).permutation(n)
    a, b = int(parts[0] * n), int((parts[0] + parts[1]) * n)
    return np.sort(rows[:a]), np.sort(rows[a:b]), np.sort(rows[b:])
