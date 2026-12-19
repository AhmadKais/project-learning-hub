"""Softmax regression trained with gradient descent: forward, loss, backward, step."""
import numpy as np


def features(d):
    """The input of the classifier: the rating gap, and its size (close games end in draws more)."""
    raise NotImplementedError("stage 3")


def softmax(z):
    raise NotImplementedError("stage 3")


class SoftmaxGD:
    def __init__(self, n_features=2, classes=3, lr=1.0):
        self.lr = lr
        self.W = np.zeros((n_features, classes))
        self.b = np.zeros(classes)

    def forward(self, Z):
        return softmax(Z @ self.W + self.b)

    def loss(self, Z, y):
        raise NotImplementedError("stage 3")

    def backward(self, Z, y):
        raise NotImplementedError("stage 3")

    def step(self, dW, db):
        raise NotImplementedError("stage 3")

    def fit(self, Z, y, Zv, yv, epochs, callbacks=()):
        raise NotImplementedError("stage 3")

    def get_weights(self):
        return self.W.copy(), self.b.copy()

    def set_weights(self, weights):
        self.W, self.b = weights[0].copy(), weights[1].copy()
