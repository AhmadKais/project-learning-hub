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
        raise NotImplementedError("stage 5")

    def loss(self, X, y):
        raise NotImplementedError("stage 5")

    def backward(self, X, y):
        raise NotImplementedError("stage 5")

    def step(self):
        raise NotImplementedError("stage 5")

    def fit(self, X, y, X_val=None, y_val=None, callbacks=()):
        raise NotImplementedError("stage 5")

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
