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
        raise NotImplementedError("stage 4")

    def restore(self, model):
        raise NotImplementedError("stage 4")


class HistoryLogger(Callback):
    def __init__(self):
        self.history = []

    def on_epoch_end(self, trainer, epoch, logs):
        raise NotImplementedError("stage 4")
