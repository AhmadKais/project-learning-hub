"""Logistic regression and a small neural network, written with numpy only."""
from abc import ABC, abstractmethod

import numpy as np


def sigmoid(z):
    raise NotImplementedError("stage 3")


class Model(ABC):
    kind = ""

    @abstractmethod
    def forward(self, X):
        """Return P(cancel) for every row."""

    @abstractmethod
    def backward(self, X, y):
        """Compute the gradients of the loss."""

    def step(self, lr):
        raise NotImplementedError("stage 3")

    def predict_proba(self, X):
        return self.forward(X)

    def loss(self, X, y):
        raise NotImplementedError("stage 3")

    def get_params(self):
        raise NotImplementedError("stage 3")

    def set_params(self, d):
        raise NotImplementedError("stage 3")


class LogisticGD(Model):
    kind = "logistic"
    params = ["w", "b"]
    weights = ["w"]

    def __init__(self, n_features, lam=1e-4):
        self.lam = lam
        self.w = np.zeros(n_features)
        self.b = np.array(0.0)

    def forward(self, X):
        raise NotImplementedError("stage 3")

    def backward(self, X, y):
        raise NotImplementedError("stage 3")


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
        raise NotImplementedError("stage 4")

    def backward(self, X, y):
        raise NotImplementedError("stage 4")


def make_model(kind, n_features, hidden=32, lam=1e-4):
    raise NotImplementedError("stage 4")
