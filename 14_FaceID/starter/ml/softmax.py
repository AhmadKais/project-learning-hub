"""Softmax regression from scratch: forward, loss, backward, step."""
import numpy as np

from ml.classifier import Classifier


def softmax(z):
    raise NotImplementedError("stage 3")


class SoftmaxClassifier(Classifier):
    def __init__(self, n_classes, lr=0.1, lam=0.001, batch=60, seed=0):
        self.n_classes = n_classes
        self.lr = lr
        self.lam = lam
        self.batch = batch
        self.rng = np.random.default_rng(seed)
        self.W = None

    def start(self, n_features):
        self.W = self.rng.normal(0, 0.01, (n_features, self.n_classes))
        self.b = np.zeros(self.n_classes)

    def forward(self, Z):
        raise NotImplementedError("stage 3")

    def predict_proba(self, Z):
        return self.forward(Z)

    def cross_entropy(self, Z, y):
        raise NotImplementedError("stage 3")

    def loss(self, Z, y):
        raise NotImplementedError("stage 3")

    def backward(self, Z, y):
        raise NotImplementedError("stage 3")

    def step(self, dW, db):
        raise NotImplementedError("stage 3")

    def train_epoch(self, Z, y):
        raise NotImplementedError("stage 3")

    def fit(self, Z, y, epochs=500):
        if self.W is None:
            self.start(Z.shape[1])
        for _ in range(epochs):
            self.train_epoch(Z, y)
        return self

    def get_weights(self):
        return self.W.copy(), self.b.copy()

    def set_weights(self, weights):
        self.W, self.b = weights[0].copy(), weights[1].copy()
