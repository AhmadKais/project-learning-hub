"""Mini-batch gradient descent with callbacks."""
import numpy as np

from ml.evaluator import auc, metrics


class Trainer:
    def __init__(self, model, lr=0.05, epochs=40, batch=128, callbacks=None, seed=0):
        self.model = model
        self.lr = lr
        self.epochs = epochs
        self.batch = batch
        self.callbacks = callbacks or []
        self.rng = np.random.default_rng(seed)
        self.stop = False

    def run_epoch(self, X, y):
        raise NotImplementedError("stage 3")

    def fit(self, X, y, Xv, yv):
        raise NotImplementedError("stage 3")
