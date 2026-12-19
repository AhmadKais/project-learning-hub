"""Observers called after every epoch. The training loop does not know what they do."""


class Callback:
    stop = False

    def on_epoch_end(self, epoch, logs, model):
        pass


class HistoryLogger(Callback):
    def __init__(self, save=None):
        self.rows = []
        self.save = save           # e.g. a function that writes the row to the database

    def on_epoch_end(self, epoch, logs, model):
        row = {"epoch": epoch, **logs}
        self.rows.append(row)
        if self.save:
            self.save(row)


class EarlyStopping(Callback):
    """Stop when the validation loss has not improved for `patience` epochs, and keep the best weights."""

    def __init__(self, patience=50, min_delta=1e-6):
        self.patience, self.min_delta = patience, min_delta
        self.best = float("inf")
        self.best_epoch = 0
        self.weights = None
        self.wait = 0

    def on_epoch_end(self, epoch, logs, model):
        if logs["val_loss"] < self.best - self.min_delta:
            self.best, self.best_epoch, self.wait = logs["val_loss"], epoch, 0
            self.weights = model.get_weights()
        else:
            self.wait += 1
            self.stop = self.wait >= self.patience

    def restore(self, model):
        if self.weights is not None:
            model.set_weights(self.weights)
