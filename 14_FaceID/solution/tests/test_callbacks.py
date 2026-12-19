import numpy as np

from ml.callbacks import EarlyStopping, HistoryLogger
from ml.softmax import SoftmaxClassifier
from ml.trainer import Trainer


class FakeModel:
    def __init__(self):
        self.weights = 0

    def get_weights(self):
        return self.weights

    def set_weights(self, w):
        self.weights = w


def test_early_stopping_waits_then_stops_and_keeps_the_best():
    stop, model = EarlyStopping(patience=3), FakeModel()
    for epoch, loss in enumerate([5, 4, 3, 3.5, 3.6, 3.7, 3.8], start=1):
        model.weights = epoch
        stop.on_epoch_end(epoch, {"val_loss": loss}, model)
        if stop.stop:
            break
    assert stop.best_epoch == 3 and epoch == 6
    stop.on_train_end(model)
    assert model.weights == 3


def test_trainer_history_and_callbacks():
    rng = np.random.default_rng(0)
    Z = rng.normal(size=(40, 4))
    y = (Z[:, 0] > 0).astype(int)
    seen = []

    class Spy(HistoryLogger):
        def __init__(self):
            super().__init__(None, 7)

        def on_epoch_end(self, epoch, logs, model):
            seen.append((epoch, sorted(logs)))

    history = Trainer(SoftmaxClassifier(2), [Spy()], epochs=5).fit(Z, y, Z, y)
    assert len(history) == 5 and seen[0][0] == 1
    assert seen[0][1] == ["epoch", "train_loss", "val_acc", "val_loss"]


def test_history_logger_writes_every_epoch():
    rows = []

    class FakeRuns:
        def add_epoch(self, *row):
            rows.append(row)

    logger = HistoryLogger(FakeRuns(), run_id=3)
    logger.on_epoch_end(1, {"train_loss": 1.0, "val_loss": 2.0, "val_acc": 0.5}, None)
    assert rows == [(3, 1, 1.0, 2.0, 0.5)]
