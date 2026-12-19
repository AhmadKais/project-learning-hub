import numpy as np

from ml.callbacks import Checkpoint, EarlyStopping, HistoryLogger
from ml.tuning import choose, sweep_k, tune_knn
from ml.fold_distances import FoldDistances
from ml.weights import learn_weights


def test_logger_and_checkpoint():
    saved = []
    log, best = HistoryLogger(saved.append), Checkpoint("loss", "min")
    for step, loss in enumerate([3.0, 1.0, 2.0]):
        for cb in (log, best):
            cb.on_end(step, {"loss": loss, "state": [loss]})
    assert len(log.rows) == 3 and saved[1] == {"step": 1, "loss": 1.0}
    assert best.best == 1.0 and best.best_step == 1 and best.state == [1.0]


def test_early_stopping():
    stop = EarlyStopping("f1", "max", patience=2, min_delta=0.01)
    for step, f1 in enumerate([0.5, 0.6, 0.605, 0.6]):
        stop.on_end(step, {"f1": f1})
    assert stop.stop and stop.best == 0.6


def test_choose_prefers_recall_when_close():
    table = [{"macro_f1": 0.600, "recall_high": 0.50}, {"macro_f1": 0.597, "recall_high": 0.62},
             {"macro_f1": 0.580, "recall_high": 0.90}]
    assert choose(table, 0.005)["recall_high"] == 0.62


def test_k_sweep_stops(wines, cfg):
    X, y = wines
    cfg.KS, cfg.K_PATIENCE = list(range(1, 60, 2)), 3
    f = FoldDistances(X[:200], y[:200], X[200:], y[200:], np.ones(12), 1, 59)
    rows = sweep_k([f], 0, cfg, [f.nearest()])
    assert 4 <= len(rows) < 30


def test_tune(wines, cfg):
    best, table = tune_knn(*wines, cfg)
    assert best["k"] in cfg.KS and best["p"] in (1, 2) and len(table) <= 2 * 2 * 4


def test_noise_loses_weight(wines, cfg):
    X, y = wines
    X = X.copy()
    X[:, 0] *= 4                              # a loud feature that is only noise
    log = HistoryLogger()
    w, score = learn_weights(X, y, 7, 1, 0, cfg, [log])
    assert w[0] < 1 and w[10] >= 1 and score >= log.rows[0]["score"]
    assert len(log.rows) <= cfg.MAX_ROUNDS + 1
