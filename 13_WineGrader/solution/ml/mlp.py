"""A small network: 12 inputs -> H ReLU neurons (with dropout) -> 3 softmax outputs."""
import numpy as np

from ml.netfit import output_grad, softmax
from ml.softmax import SoftmaxClassifier


class NeuralNetClassifier(SoftmaxClassifier):
    name = "mlp"

    def __init__(self, cfg, hidden=32, lr=0.05, dropout=0.0, seed=0):
        super().__init__(cfg, lr, seed)
        self.hidden, self.dropout = hidden, dropout
        self.rng = np.random.default_rng(seed + 1)

    def start(self, d, classes=3):
        rng = np.random.default_rng(self.seed)
        self.W1 = rng.normal(0, np.sqrt(2 / d), (d, self.hidden))      # He: keeps the signal size
        self.b1 = np.zeros(self.hidden)
        self.W2 = rng.normal(0, np.sqrt(2 / self.hidden), (self.hidden, classes))
        self.b2 = np.zeros(classes)

    def params(self):
        return [self.W1, self.b1, self.W2, self.b2]

    def forward(self, X, train=False):
        self.X = X
        self.A1 = X @ self.W1 + self.b1
        self.H = np.maximum(self.A1, 0)                                  # ReLU
        self.mask = None
        if train and self.dropout > 0:
            self.mask = (self.rng.random(self.H.shape) >= self.dropout) / (1 - self.dropout)
            self.H = self.H * self.mask
        return softmax(self.H @ self.W2 + self.b2)

    def backward(self, P, y, cw):
        d2 = output_grad(P, y, cw)
        dW2, db2 = self.H.T @ d2, d2.sum(axis=0)
        dH = d2 @ self.W2.T
        if self.mask is not None:
            dH = dH * self.mask
        dA1 = dH * (self.A1 > 0)                                         # ReLU derivative
        return [self.X.T @ dA1, dA1.sum(axis=0), dW2, db2]
