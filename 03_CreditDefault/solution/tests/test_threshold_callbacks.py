import numpy as np
import pytest

from ml.callbacks import EarlyStopping, HistoryLogger
from ml.metrics import confusion, precision_recall, report, roc_curve
from ml.models import LogisticGD
from ml.threshold import ThresholdPicker
from ml.tuning import grid_logistic
from tests.conftest import make_customers


def test_confusion_precision_recall():
    y, p = [1, 1, 0, 0, 1], [0.9, 0.4, 0.6, 0.1, 0.7]
    assert confusion(y, p, 0.5) == (2, 1, 1, 1)
    assert precision_recall(y, p, 0.5) == pytest.approx((2 / 3, 2 / 3))
    assert report(y, p, 0.95)["called"] == 0 and precision_recall(y, p, 0.95) == (0.0, 0.0)


def test_threshold():
    """Worked by hand: a call costs 10, a missed default 50.
    t = 0.1 -> 4 calls (40) + 0 missed = 40;   t = 0.3 -> 4 calls (40) + 0 missed = 40;
    t = 0.4 -> 3 calls (30) + 1 missed (50) = 80;   t = 0.5 -> 2 calls (20) + 1 missed (50) = 70.
    0.1 and 0.3 cost the same - the higher one wins (fewer calls for the same money)."""
    y, p = np.array([1, 1, 0, 1, 0]), np.array([0.9, 0.6, 0.45, 0.35, 0.05])
    picker = ThresholdPicker(10, 50, grid=np.array([0.1, 0.3, 0.4, 0.5]))
    assert [c for _, c in picker.table(y, p)] == [40, 40, 80, 70]
    assert picker.pick(y, p) == 0.3
    assert ThresholdPicker(10, 1000).pick(y, p) <= 0.35      # expensive debts: call more people


def test_roc_curve_ends():
    fpr, tpr = roc_curve([0, 1, 1, 0], [0.2, 0.9, 0.6, 0.7])
    assert (fpr[0], tpr[0], fpr[-1], tpr[-1]) == (0, 0, 1, 1)
    assert tpr[1] == 0.5 and fpr[2] == 0.5


def test_early_stopping_keeps_the_best_weights():
    stop = EarlyStopping(patience=2)
    model = LogisticGD(1)
    for epoch, loss in enumerate([0.6, 0.5, 0.55, 0.56], start=1):
        model.w[0] = epoch
        stop.on_epoch_end(epoch, {"val_loss": loss}, model)
    assert stop.stop and stop.best_epoch == 2
    stop.restore(model)
    assert model.w[0] == 2


def test_history_logger_saves_every_epoch():
    saved = []
    log = HistoryLogger(saved.append)
    log.on_epoch_end(1, {"val_loss": 0.5}, None)
    assert log.rows == saved == [{"epoch": 1, "val_loss": 0.5}]


def test_grid_picks_the_best(cfg):
    from ml.preprocess import Preprocessor
    X, y = make_customers(500)
    Z = Preprocessor(cfg).fit(X[:350]).transform(X)
    best, rows = grid_logistic(Z[:350], y[:350], Z[350:], y[350:], cfg)
    assert len(rows) == 2 and best["val_auc"] == max(r["val_auc"] for r in rows)
