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
        raise NotImplementedError("stage 3")

    def on_train_end(self, model):
        raise NotImplementedError("stage 3")


class HistoryLogger(Callback):
    """Save every epoch in the database."""

    def __init__(self, runs, run_id):
        self.runs = runs
        self.run_id = run_id

    def on_epoch_end(self, epoch, logs, model):
        self.runs.add_epoch(self.run_id, epoch, logs["train_loss"], logs["val_loss"], logs["val_acc"])
