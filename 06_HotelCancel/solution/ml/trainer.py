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
        order = self.rng.permutation(len(y))
        for i in range(0, len(y), self.batch):
            idx = order[i:i + self.batch]
            self.model.backward(X[idx], y[idx])
            self.model.step(self.lr)

    def fit(self, X, y, Xv, yv):
        self.stop = False
        for epoch in range(1, self.epochs + 1):
            self.run_epoch(X, y)
            pv = self.model.predict_proba(Xv)
            logs = {"train_loss": self.model.loss(X, y), "val_loss": self.model.loss(Xv, yv),
                    "val_auc": auc(yv, pv), "val_f1": metrics(yv, pv)["f1"]}
            for cb in self.callbacks:
                cb.on_epoch_end(self, epoch, logs)
            if self.stop:
                break
        for cb in self.callbacks:
            if hasattr(cb, "restore"):
                cb.restore(self.model)
        return self.model
