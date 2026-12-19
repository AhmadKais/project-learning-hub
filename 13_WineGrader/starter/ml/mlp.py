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
        raise NotImplementedError("stage 6b")

    def backward(self, P, y, cw):
        raise NotImplementedError("stage 6b")
