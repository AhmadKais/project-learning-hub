"""Logistic regression written from scratch: forward, loss, backward, update."""
import numpy as np


def sigmoid(z):
    return 1.0 / (1.0 + np.exp(-np.clip(z, -30, 30)))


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
        return sigmoid(X @ self.w + self.b)

    def loss(self, X, y):
        """Log-loss plus the L2 penalty reg/2 * sum(w^2)."""
        p = np.clip(self.predict_proba(X), 1e-12, 1 - 1e-12)
        return float(-np.mean(y * np.log(p) + (1 - y) * np.log(1 - p)) + self.reg / 2 * np.sum(self.w ** 2))

    def gradients(self, X, y):
        """Backward: dL/dw = X.T @ (p - y) / n + reg * w,  dL/db = mean(p - y)."""
        err = self.predict_proba(X) - y
        return X.T @ err / len(y) + self.reg * self.w, float(err.mean())

    def update(self, dw, db):
        self.w -= self.lr * dw
        self.b -= self.lr * db

    def train_epoch(self, X, y, batch=64):
        order = self.rng.permutation(len(y))
        for i in range(0, len(y), batch):
            idx = order[i:i + batch]
            self.update(*self.gradients(X[idx], y[idx]))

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
