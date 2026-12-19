"""Scalers: learn from the training part only, then change train and test the same way."""
import numpy as np


class StandardScaler:
    name = "zscore"

    def fit(self, X):
        self.a = X.mean(axis=0)
        self.b = X.std(axis=0)
        self.b[self.b == 0] = 1  # a constant column
        return self

    def transform(self, X):
        return (X - self.a) / self.b

    def inverse(self, X):
        return X * self.b + self.a

    def to_dict(self):
        return {"scaling": self.name, "a": self.a.tolist(), "b": self.b.tolist()}


class MinMaxScaler(StandardScaler):
    name = "minmax"

    def fit(self, X):
        self.a = X.min(axis=0)
        self.b = X.max(axis=0) - self.a
        self.b[self.b == 0] = 1
        return self


class NoScaler(StandardScaler):
    name = "none"

    def fit(self, X):
        self.a = np.zeros(X.shape[1])
        self.b = np.ones(X.shape[1])
        return self


def make_scaler(name):
    return {"zscore": StandardScaler, "minmax": MinMaxScaler, "none": NoScaler}[name]()


def from_dict(d):
    s = make_scaler(d["scaling"])
    s.a, s.b = np.array(d["a"]), np.array(d["b"])
    return s
