"""Logistic regression written from scratch: forward, loss, backward, update."""
import numpy as np


def sigmoid(z):
    raise NotImplementedError("stage 4")


class LogisticRegression:
    name = "logistic_regression"

    def __init__(self, lr=0.1, reg=0.001, seed=0):
        self.lr = lr
        self.reg = reg
        self.rng = np.random.default_rng(seed)
        self.w = None
        self.b = 0.0

    def start(self, d):
        self.w = np.zeros(d)
        self.b = 0.0

    def predict_proba(self, X):
        """Forward: p = sigmoid(X @ w + b)."""
        raise NotImplementedError("stage 4")

    def loss(self, X, y):
        """Log-loss plus the L2 penalty reg/2 * sum(w^2)."""
        raise NotImplementedError("stage 4")

    def gradients(self, X, y):
        """Backward: dL/dw = X.T @ (p - y) / n + reg * w,  dL/db = mean(p - y)."""
        raise NotImplementedError("stage 4")

    def update(self, dw, db):
        raise NotImplementedError("stage 4")

    def train_epoch(self, X, y, batch=64):
        raise NotImplementedError("stage 4")

    def fit(self, X, y, epochs=100, batch=64):
        self.start(X.shape[1])
        for _ in range(epochs):
            self.train_epoch(X, y, batch)
        return self

    def contributions(self, x):
        """For one scaled row: weight * value of every feature."""
        return self.w * x

    def to_dict(self):
        return {"model": self.name, "weights": self.w.tolist(), "bias": self.b, "lr": self.lr,
                "reg": self.reg}

    @staticmethod
    def from_dict(d):
        m = LogisticRegression(d["lr"], d["reg"])
        m.w, m.b = np.array(d["weights"]), d["bias"]
        return m
