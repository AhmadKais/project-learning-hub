"""Things the training loop tells after every epoch (Observer)."""


class Callback:
    stop = False

    def on_epoch_end(self, epoch, logs, model):
        pass

    def on_train_end(self, model):
        pass


class EarlyStopping(Callback):
    """Stop when the validation loss did not get better for `patience` epochs; keep the best weights."""

    def __init__(self, patience=30):
        self.patience = patience
        self.best_loss = None
        self.best_epoch = 0
        self.best_weights = None
        self.stop = False

    def on_epoch_end(self, epoch, logs, model):
        if self.best_loss is None or logs["val_loss"] < self.best_loss:
            self.best_loss = logs["val_loss"]
            self.best_epoch = epoch
            self.best_weights = model.get_weights()
        elif epoch - self.best_epoch >= self.patience:
            self.stop = True

    def on_train_end(self, model):
        if self.best_weights is not None:
            model.set_weights(self.best_weights)


class HistoryLogger(Callback):
    """Save every epoch in the database."""

    def __init__(self, runs, run_id):
        self.runs = runs
        self.run_id = run_id

    def on_epoch_end(self, epoch, logs, model):
        self.runs.add_epoch(self.run_id, epoch, logs["train_loss"], logs["val_loss"], logs["val_acc"])
