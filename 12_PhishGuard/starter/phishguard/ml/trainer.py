"""The training loop: one epoch, then the metrics, then the callbacks."""
import time

from phishguard.ml.evaluator import metrics


class Trainer:
    def __init__(self, model, callbacks=(), epochs=200, batch=64):
        self.model = model
        self.callbacks = list(callbacks)
        self.epochs = epochs
        self.batch = batch
        self.stop = False
        self.history = []

    def fit(self, X, y, Xv, yv):
        raise NotImplementedError("stage 5")
