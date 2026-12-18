"""Callbacks watch the training without changing the training loop."""
from abc import ABC, abstractmethod


class Callback(ABC):
    @abstractmethod
    def on_epoch_end(self, trainer, epoch, logs):
        """Called after every epoch with the numbers of that epoch."""


class EarlyStopping(Callback):
    def __init__(self, patience=8, monitor="val_auc"):
        self.patience = patience
        self.monitor = monitor
        self.best = -1.0
        self.best_epoch = 0
        self.best_params = None

    def on_epoch_end(self, trainer, epoch, logs):
        if logs[self.monitor] > self.best:
            self.best = logs[self.monitor]
            self.best_epoch = epoch
            self.best_params = trainer.model.get_params()
        elif epoch - self.best_epoch >= self.patience:
            trainer.stop = True

    def restore(self, model):
        if self.best_params is not None:
            model.set_params(self.best_params)


class HistoryLogger(Callback):
    def __init__(self):
        self.history = []

    def on_epoch_end(self, trainer, epoch, logs):
        self.history.append(dict(logs, epoch=epoch))
