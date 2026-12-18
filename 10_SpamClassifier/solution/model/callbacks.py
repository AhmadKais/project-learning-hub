"""Callbacks watch the training (Observer)."""
from abc import ABC, abstractmethod


class Callback(ABC):
    @abstractmethod
    def on_epoch_end(self, model, epoch, logs):
        """Called after every epoch."""

    def on_train_end(self, model):
        pass


class LossLogger(Callback):
    def __init__(self):
        self.history = []

    def on_epoch_end(self, model, epoch, logs):
        self.history.append(dict(logs, epoch=epoch))


class Checkpoint(Callback):
    """Keep the weights of the epoch with the lowest validation loss."""

    def __init__(self):
        self.best = float("inf")
        self.best_epoch = 0
        self.saved = None

    def on_epoch_end(self, model, epoch, logs):
        if logs["val_loss"] < self.best:
            self.best = logs["val_loss"]
            self.best_epoch = epoch
            self.saved = (model.w.copy(), model.b)

    def on_train_end(self, model):
        if self.saved is not None:
            model.w, model.b = self.saved[0].copy(), self.saved[1]


class EarlyStopping(Callback):
    def __init__(self, patience=5):
        self.patience = patience
        self.best = float("inf")
        self.wait = 0

    def on_epoch_end(self, model, epoch, logs):
        if logs["val_loss"] < self.best:
            self.best = logs["val_loss"]
            self.wait = 0
        else:
            self.wait += 1
            if self.wait >= self.patience:
                model.stop = True


class FunctionCallback(Callback):
    """Calls any function, for example to send the epoch to the screen."""

    def __init__(self, fn):
        self.fn = fn

    def on_epoch_end(self, model, epoch, logs):
        self.fn(epoch, logs)
