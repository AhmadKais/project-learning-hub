"""Logistic regression and a small neural network, written with numpy only."""
from abc import ABC, abstractmethod

import numpy as np


def sigmoid(z):
    return 1.0 / (1.0 + np.exp(-np.clip(z, -30, 30)))


class Model(ABC):
    kind = ""

    @abstractmethod
    def forward(self, X):
        """Return P(cancel) for every row."""

    @abstractmethod
    def backward(self, X, y):
        """Compute the gradients of the loss."""

    def step(self, lr):
        for name in self.params:
            setattr(self, name, getattr(self, name) - lr * self.grads[name])

    def predict_proba(self, X):
        return self.forward(X)

    def loss(self, X, y):
        p = np.clip(self.forward(X), 1e-12, 1 - 1e-12)
        ce = -np.mean(y * np.log(p) + (1 - y) * np.log(1 - p))
        return ce + self.lam / 2 * sum(np.sum(getattr(self, n) ** 2) for n in self.weights)

    def get_params(self):
        return {n: np.array(getattr(self, n), dtype=float) for n in self.params}

    def set_params(self, d):
        for n in self.params:
            setattr(self, n, np.array(d[n], dtype=float))


class LogisticGD(Model):
    kind = "logistic"
    params = ["w", "b"]
    weights = ["w"]

    def __init__(self, n_features, lam=1e-4):
        self.lam = lam
        self.w = np.zeros(n_features)
        self.b = np.array(0.0)

    def forward(self, X):
        return sigmoid(X @ self.w + self.b)

    def backward(self, X, y):
        e = (self.forward(X) - y) / len(y)
        self.grads = {"w": X.T @ e + self.lam * self.w, "b": np.array(e.sum())}


class MLP(Model):
    kind = "mlp"
    params = ["W1", "b1", "w2", "b2"]
    weights = ["W1", "w2"]

    def __init__(self, n_features, hidden=32, lam=1e-4, seed=0):
        rng = np.random.default_rng(seed)
        self.lam = lam
        self.hidden = hidden
        self.W1 = rng.normal(0, np.sqrt(2 / n_features), (n_features, hidden))
        self.b1 = np.zeros(hidden)
        self.w2 = rng.normal(0, np.sqrt(1 / hidden), hidden)
        self.b2 = np.array(0.0)

    def forward(self, X):
        self.h = np.maximum(0, X @ self.W1 + self.b1)
        return sigmoid(self.h @ self.w2 + self.b2)

    def backward(self, X, y):
        e = (self.forward(X) - y) / len(y)
        dh = np.outer(e, self.w2) * (self.h > 0)
        self.grads = {"W1": X.T @ dh + self.lam * self.W1, "b1": dh.sum(axis=0),
                      "w2": self.h.T @ e + self.lam * self.w2, "b2": np.array(e.sum())}


def make_model(kind, n_features, hidden=32, lam=1e-4):
    if kind == "logistic":
        return LogisticGD(n_features, lam)
    return MLP(n_features, hidden, lam)
