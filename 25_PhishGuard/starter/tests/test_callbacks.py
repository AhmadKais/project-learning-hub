import numpy as np

from phishguard.ml.callbacks import Checkpoint, EarlyStopping, ReduceLR
from phishguard.ml.logistic import LogisticRegression
from phishguard.ml.trainer import Trainer


class FakeTrainer:
    def __init__(self):
        self.model = LogisticRegression(lr=0.4)
        self.model.start(2)
        self.stop = False


def feed(cb, trainer, f1s):
    for epoch, f1 in enumerate(f1s, 1):
        trainer.model.w = np.array([epoch, epoch], dtype=float)
        cb.on_epoch_end(trainer, epoch, {"val_f1": f1})


def test_checkpoint_keeps_the_best():
    t, cp = FakeTrainer(), Checkpoint()
    feed(cp, t, [0.5, 0.8, 0.7, 0.6])
    cp.on_train_end(t)
    assert cp.best_epoch == 2 and list(t.model.w) == [2, 2]


def test_early_stopping_after_10():
    t, es = FakeTrainer(), EarlyStopping(10)
    feed(es, t, [0.8] + [0.7] * 9)
    assert not t.stop
    feed(es, t, [0.7])
    assert t.stop


def test_reduce_lr_after_5():
    t, rl = FakeTrainer(), ReduceLR(5)
    feed(rl, t, [0.8] + [0.7] * 5)
    assert t.model.lr == 0.2


def test_trainer_records_every_epoch(toy):
    X, y = toy
    trainer = Trainer(LogisticRegression(0.1), [EarlyStopping(3)], epochs=50)
    history = trainer.fit(X, y, X, y)
    assert set(history[0]) >= {"train_loss", "val_loss", "val_f1", "lr"} and len(history) < 50
