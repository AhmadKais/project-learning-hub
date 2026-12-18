"""The three callbacks of the training loop (Observer)."""


class Callback:
    def on_epoch_end(self, trainer, epoch, logs):
        pass

    def on_train_end(self, trainer):
        pass


class Checkpoint(Callback):
    """Keep the weights of the epoch with the best validation F1, put them back at the end."""

    def __init__(self):
        self.best_f1 = -1.0
        self.best_epoch = 0
        self.saved = None

    def on_epoch_end(self, trainer, epoch, logs):
        if logs["val_f1"] > self.best_f1:
            self.best_f1 = logs["val_f1"]
            self.best_epoch = epoch
            self.saved = (trainer.model.w.copy(), trainer.model.b)

    def on_train_end(self, trainer):
        if self.saved:
            trainer.model.w, trainer.model.b = self.saved[0].copy(), self.saved[1]


class EarlyStopping(Callback):
    """Stop after `patience` epochs without a better validation F1."""

    def __init__(self, patience=10):
        self.patience = patience
        self.best = -1.0
        self.wait = 0

    def on_epoch_end(self, trainer, epoch, logs):
        if logs["val_f1"] > self.best:
            self.best, self.wait = logs["val_f1"], 0
        else:
            self.wait += 1
            if self.wait >= self.patience:
                trainer.stop = True


class ReduceLR(Callback):
    """Halve the learning rate after `patience` epochs without a better validation F1."""

    def __init__(self, patience=5, factor=0.5):
        self.patience = patience
        self.factor = factor
        self.best = -1.0
        self.wait = 0

    def on_epoch_end(self, trainer, epoch, logs):
        if logs["val_f1"] > self.best:
            self.best, self.wait = logs["val_f1"], 0
        else:
            self.wait += 1
            if self.wait >= self.patience:
                trainer.model.lr *= self.factor
                self.wait = 0
