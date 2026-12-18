"""(x - mean) / std, with the mean and std of the TRAIN part only."""
import numpy as np


class Scaler:
    def __init__(self):
        self.mean = None
        self.std = None

    def fit(self, X):
        raise NotImplementedError("stage 3")

    def transform(self, X):
        raise NotImplementedError("stage 3")

    def to_dict(self):
        return {"mean": self.mean.tolist(), "std": self.std.tolist()}

    @staticmethod
    def from_dict(d):
        s = Scaler()
        s.mean, s.std = np.array(d["mean"]), np.array(d["std"])
        return s
