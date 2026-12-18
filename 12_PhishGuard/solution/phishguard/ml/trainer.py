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
        start = time.time()
        self.model.start(X.shape[1])
        for epoch in range(1, self.epochs + 1):
            self.model.train_epoch(X, y, self.batch)
            m = metrics(yv, self.model.predict_proba(Xv))
            logs = {"epoch": epoch, "train_loss": self.model.loss(X, y),
                    "val_loss": self.model.loss(Xv, yv), "val_precision": m["precision"],
                    "val_recall": m["recall"], "val_f1": m["f1"], "lr": self.model.lr}
            self.history.append(logs)
            for cb in self.callbacks:
                cb.on_epoch_end(self, epoch, logs)
            if self.stop:
                break
        for cb in self.callbacks:
            cb.on_train_end(self)
        self.duration = time.time() - start
        return self.history
