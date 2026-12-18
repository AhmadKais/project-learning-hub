"""(x - mean) / std, with the mean and std of the TRAIN part only."""
import numpy as np


class Scaler:
    def __init__(self):
        self.mean = None
        self.std = None

    def fit(self, X):
        self.mean = X.mean(axis=0)
        self.std = X.std(axis=0)
        self.std[self.std == 0] = 1.0  # a feature that never changes: do not divide by 0
        return self

    def transform(self, X):
        return (np.asarray(X, dtype=float) - self.mean) / self.std

    def to_dict(self):
        return {"mean": self.mean.tolist(), "std": self.std.tolist()}

    @staticmethod
    def from_dict(d):
        s = Scaler()
        s.mean, s.std = np.array(d["mean"]), np.array(d["std"])
        return s
