"""Logistic regression trained with mini-batch gradient descent, from scratch."""
import numpy as np

from model.classifier import Classifier, sigmoid
from model.metrics import auc


class LogRegClassifier(Classifier):
    name = "logreg"

    def __init__(self, lr=2.0, lam=1e-5, epochs=150, batch=64, seed=0):
        self.lr = lr
        self.lam = lam
        self.epochs = epochs
        self.batch = batch
        self.rng = np.random.default_rng(seed)
        self.w = None
        self.b = 0.0
        self.stop = False

    def forward(self, X):
        return sigmoid(np.asarray(X @ self.w).ravel() + self.b)

    def loss(self, X, y):
        p = np.clip(self.forward(X), 1e-12, 1 - 1e-12)
        return float(-np.mean(y * np.log(p) + (1 - y) * np.log(1 - p)) + self.lam * np.sum(self.w ** 2))

    def backward(self, X, y):
        g = (self.forward(X) - y) / len(y)
        self.dw = np.asarray(X.T @ g).ravel() + 2 * self.lam * self.w
        self.db = float(g.sum())

    def step(self):
        self.w -= self.lr * self.dw
        self.b -= self.lr * self.db

    def fit(self, X, y, X_val=None, y_val=None, callbacks=()):
        self.w = np.zeros(X.shape[1])
        self.b = 0.0
        self.stop = False
        for epoch in range(1, self.epochs + 1):
            order = self.rng.permutation(len(y))
            for i in range(0, len(y), self.batch):
                idx = order[i:i + self.batch]
                self.backward(X[idx], y[idx])
                self.step()
            logs = {"train_loss": self.loss(X, y)}
            if X_val is not None:
                logs["val_loss"] = self.loss(X_val, y_val)
                logs["val_auc"] = auc(y_val, self.forward(X_val))
            for cb in callbacks:
                cb.on_epoch_end(self, epoch, logs)
            if self.stop:
                break
        for cb in callbacks:
            cb.on_train_end(self)
        return self

    def predict_proba(self, X):
        return self.forward(X)

    def weights(self):
        return self.w

    def to_dict(self):
        return {"w": self.w.tolist(), "b": self.b, "lr": self.lr, "lam": self.lam}

    @staticmethod
    def from_dict(d):
        m = LogRegClassifier(d["lr"], d["lam"])
        m.w = np.array(d["w"])
        m.b = d["b"]
        return m
