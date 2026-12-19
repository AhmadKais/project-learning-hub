"""Softmax regression trained with gradient descent: forward, loss, backward, step."""
import numpy as np


def features(d):
    """The input of the classifier: the rating gap, and its size (close games end in draws more)."""
    d = np.asarray(d, dtype=float)
    return np.column_stack([d / 400, np.abs(d) / 400])


def softmax(z):
    z = z - z.max(axis=1, keepdims=True)
    e = np.exp(z)
    return e / e.sum(axis=1, keepdims=True)


class SoftmaxGD:
    def __init__(self, n_features=2, classes=3, lr=1.0):
        self.lr = lr
        self.W = np.zeros((n_features, classes))
        self.b = np.zeros(classes)

    def forward(self, Z):
        return softmax(Z @ self.W + self.b)

    def loss(self, Z, y):
        p = self.forward(Z)
        return float(-np.mean(np.log(p[np.arange(len(y)), y] + 1e-12)))

    def backward(self, Z, y):
        g = self.forward(Z)
        g[np.arange(len(y)), y] -= 1          # p - onehot
        g /= len(y)
        return Z.T @ g, g.sum(axis=0)

    def step(self, dW, db):
        self.W -= self.lr * dW
        self.b -= self.lr * db

    def fit(self, Z, y, Zv, yv, epochs, callbacks=()):
        for epoch in range(1, epochs + 1):
            self.step(*self.backward(Z, y))
            logs = {"train_loss": self.loss(Z, y), "val_loss": self.loss(Zv, yv)}
            for cb in callbacks:
                cb.on_epoch_end(epoch, logs, self)
            if any(cb.stop for cb in callbacks):
                break
        for cb in callbacks:
            if hasattr(cb, "restore"):
                cb.restore(self)
        return self

    def get_weights(self):
        return self.W.copy(), self.b.copy()

    def set_weights(self, weights):
        self.W, self.b = weights[0].copy(), weights[1].copy()
