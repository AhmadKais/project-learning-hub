"""Softmax regression: one layer, three scores, written from scratch."""
import numpy as np

from ml.classifier import Classifier
from ml.folds import stratified_holdout
from ml.netfit import output_grad, softmax, train_net, weighted_ce


class SoftmaxClassifier(Classifier):
    name = "softmax"

    def __init__(self, cfg, lr=None, seed=0):
        self.cfg, self.seed = cfg, seed
        self.lr = cfg.SOFTMAX_LR if lr is None else lr

    def start(self, d, classes=3):
        rng = np.random.default_rng(self.seed)
        self.W = rng.normal(0, 0.01, (d, classes))
        self.b = np.zeros(classes)

    def params(self):
        return [self.W, self.b]

    def forward(self, X, train=False):
        self.X = X
        return softmax(X @ self.W + self.b)

    def loss(self, X, y, cw):
        return weighted_ce(self.forward(X), y, cw)

    def backward(self, P, y, cw):
        G = output_grad(P, y, cw)
        return [self.X.T @ G, G.sum(axis=0)]

    def fit(self, X, y, Xv=None, yv=None):
        if Xv is None:
            tr, va = stratified_holdout(y, self.cfg.VAL_PART, self.seed)
            X, y, Xv, yv = X[tr], y[tr], X[va], y[va]
        self.start(X.shape[1])
        self.history, self.best_epoch = train_net(self, X, y, Xv, yv, self.lr, self.cfg, seed=self.seed)
        return self

    def predict_proba(self, X):
        return self.forward(X)

    def predict(self, X):
        return self.predict_proba(X).argmax(axis=1)
