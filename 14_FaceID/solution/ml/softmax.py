"""Softmax regression from scratch: forward, loss, backward, step."""
import numpy as np

from ml.classifier import Classifier


def softmax(z):
    z = z - z.max(axis=1, keepdims=True)  # so exp never overflows
    e = np.exp(z)
    return e / e.sum(axis=1, keepdims=True)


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
        return softmax(Z @ self.W + self.b)

    def predict_proba(self, Z):
        return self.forward(Z)

    def cross_entropy(self, Z, y):
        p = self.forward(Z)
        return -np.log(p[np.arange(len(y)), y] + 1e-12).mean()

    def loss(self, Z, y):
        return self.cross_entropy(Z, y) + self.lam / 2 * (self.W ** 2).sum()

    def backward(self, Z, y):
        g = self.forward(Z)
        g[np.arange(len(y)), y] -= 1
        g /= len(y)
        return Z.T @ g + self.lam * self.W, g.sum(axis=0)

    def step(self, dW, db):
        self.W -= self.lr * dW
        self.b -= self.lr * db

    def train_epoch(self, Z, y):
        order = self.rng.permutation(len(y))
        for start in range(0, len(y), self.batch):
            rows = order[start:start + self.batch]
            self.step(*self.backward(Z[rows], y[rows]))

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
