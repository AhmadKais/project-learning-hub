"""The classifiers, all with the same interface (Strategy): logistic regression and a small network
written with numpy, and the baseline 'everyone pays'."""
from abc import ABC, abstractmethod

import numpy as np


def sigmoid(z):
    return 1.0 / (1.0 + np.exp(-np.clip(z, -30, 30)))


class Classifier(ABC):
    name = ""
    params = []
    weights = []
    lam = 0.0
    pos_weight = 1.0          # a defaulter counts this many times in the loss (1 = no class weights)

    @abstractmethod
    def forward(self, X):
        """P(default) for every row."""

    def backward(self, X, y):
        """Fill self.grads with the gradient of the loss."""

    def step(self, lr):
        for n in self.params:
            setattr(self, n, getattr(self, n) - lr * self.grads[n])

    def predict_proba(self, X):
        return self.forward(X)

    def loss(self, X, y):
        p = np.clip(self.forward(X), 1e-12, 1 - 1e-12)
        ce = -np.mean(self.pos_weight * y * np.log(p) + (1 - y) * np.log(1 - p))
        return ce + self.lam / 2 * sum(np.sum(getattr(self, n) ** 2) for n in self.weights)

    def error(self, p, y):
        """dLoss/dz for every row: (p - y) / n, times pos_weight for the defaulters."""
        return (p - y) * (1 + (self.pos_weight - 1) * y) / len(y)

    def get_params(self):
        return {n: np.array(getattr(self, n), dtype=float) for n in self.params}

    def set_params(self, d):
        for n in self.params:
            setattr(self, n, np.array(d[n], dtype=float))


class EveryonePays(Classifier):
    """The baseline: the same small risk for everyone - right for 77.4% of the test customers."""
    name = "everyone pays"

    def __init__(self, rate=0.0):
        self.rate = rate

    def forward(self, X):
        return np.full(len(X), self.rate)


class LogisticGD(Classifier):
    name = "logistic"
    params = ["w", "b"]
    weights = ["w"]

    def __init__(self, n_features, lam=0.0, pos_weight=1.0):
        self.lam, self.pos_weight = lam, pos_weight
        self.w = np.zeros(n_features)
        self.b = np.array(0.0)

    def forward(self, X):
        return sigmoid(X @ self.w + self.b)

    def backward(self, X, y):
        e = self.error(self.forward(X), y)
        self.grads = {"w": X.T @ e + self.lam * self.w, "b": np.array(e.sum())}


class SmallMLP(Classifier):
    """One hidden layer with ReLU, then a sigmoid."""
    name = "network"
    params = ["W1", "b1", "w2", "b2"]
    weights = ["W1", "w2"]

    def __init__(self, n_features, hidden=16, lam=0.0, seed=0, pos_weight=1.0):
        rng = np.random.default_rng(seed)
        self.lam, self.hidden, self.pos_weight = lam, hidden, pos_weight
        self.W1 = rng.normal(0, np.sqrt(2 / n_features), (n_features, hidden))   # He start for ReLU
        self.b1 = np.zeros(hidden)
        self.w2 = rng.normal(0, np.sqrt(1 / hidden), hidden)
        self.b2 = np.array(0.0)

    def forward(self, X):
        self.h = np.maximum(0, X @ self.W1 + self.b1)
        return sigmoid(self.h @ self.w2 + self.b2)

    def backward(self, X, y):
        e = self.error(self.forward(X), y)
        dh = np.outer(e, self.w2) * (self.h > 0)
        self.grads = {"W1": X.T @ dh + self.lam * self.W1, "b1": dh.sum(axis=0),
                      "w2": self.h.T @ e + self.lam * self.w2, "b2": np.array(e.sum())}
