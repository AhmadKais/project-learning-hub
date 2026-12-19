"""The training loop. It knows nothing about screens or databases - the callbacks do."""


class Trainer:
    def __init__(self, model, callbacks=(), epochs=500):
        self.model = model
        self.callbacks = list(callbacks)
        self.epochs = epochs

    def fit(self, Z, y, Zv, yv):
        """Train and return the history: one dict per epoch."""
        raise NotImplementedError("stage 3")
