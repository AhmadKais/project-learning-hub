"""The training loop. It knows nothing about screens or databases - the callbacks do."""


class Trainer:
    def __init__(self, model, callbacks=(), epochs=500):
        self.model = model
        self.callbacks = list(callbacks)
        self.epochs = epochs

    def fit(self, Z, y, Zv, yv):
        """Train and return the history: one dict per epoch."""
        if self.model.W is None:
            self.model.start(Z.shape[1])
        history = []
        for epoch in range(1, self.epochs + 1):
            self.model.train_epoch(Z, y)
            logs = {"epoch": epoch,
                    "train_loss": self.model.loss(Z, y),
                    "val_loss": self.model.loss(Zv, yv),
                    "val_acc": (self.model.predict(Zv) == yv).mean()}
            history.append(logs)
            for cb in self.callbacks:
                cb.on_epoch_end(epoch, logs, self.model)
            if any(cb.stop for cb in self.callbacks):
                break
        for cb in self.callbacks:
            cb.on_train_end(self.model)
        return history
