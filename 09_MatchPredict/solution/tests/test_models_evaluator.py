import numpy as np
import pytest

from ml.evaluator import accuracy, brier, by_group, calibration, log_loss, report
from ml.models import EloDrawModel, EloSoftmaxModel, FrequencyModel
from ml.tuning import grid_elo, grid_lr, gaps


def test_log_loss_brier_accuracy_by_hand():
    p = np.array([[0.5, 0.3, 0.2], [0.1, 0.1, 0.8]])
    y = np.array([0, 1])
    assert log_loss(p, y) == pytest.approx(-(np.log(0.5) + np.log(0.1)) / 2)
    assert brier(p, y) == pytest.approx(((0.25 + 0.09 + 0.04) + (0.01 + 0.81 + 0.64)) / 2)
    assert accuracy(p, y) == 0.5


def test_uniform_guess_is_log_3():
    assert log_loss(np.full((4, 3), 1 / 3), np.array([0, 1, 2, 0])) == pytest.approx(np.log(3))


def test_calibration_bins():
    rows = calibration([0.05, 0.08, 0.95, 1.0], [0, 1, 1, 1], bins=10)
    assert [r["n"] for r in rows] == [2, 2]
    assert rows[0]["actual"] == 0.5 and rows[1]["predicted"] == pytest.approx(0.975)


def test_by_group():
    p, y = np.full((4, 3), 1 / 3), np.array([0, 0, 1, 2])
    g = by_group(p, y, ["Asia", "Asia", "Europe", "Europe"])
    assert set(g) == {"Asia", "Europe"} and g["Asia"]["n"] == 2


def test_frequency_and_fixed_draw():
    d, y = np.array([0.0, 100, -100, 50]), np.array([0, 0, 1, 2])
    f = FrequencyModel().fit(d, y)
    assert f.predict_proba([5, 6]).tolist() == [[0.5, 0.25, 0.25]] * 2
    e = EloDrawModel().fit(d, y).predict_proba(np.array([0.0, 400]))
    assert np.allclose(e.sum(axis=1), 1) and e[0, 0] == e[0, 2] and e[1, 1] == 0.25


def test_softmax_beats_both_baselines(league):
    from ml.elo import EloRater
    d = np.array(EloRater(40, 100).run(league))
    y = np.array([m.outcome for m in league])
    tr, va, te = slice(0, 900), slice(900, 1200), slice(1200, None)
    losses = {}
    for m in [FrequencyModel(), EloDrawModel(), EloSoftmaxModel(1.0, 500, 20)]:
        losses[m.name] = report(m.fit(d[tr], y[tr], d[va], y[va]).predict_proba(d[te]), y[te])["log_loss"]
    assert losses["elo + softmax"] < losses["elo + fixed draw"] < losses["frequencies"]


def test_grids_pick_the_lowest(league, cfg):
    y = np.array([m.outcome for m in league])
    train = [i for i, m in enumerate(league) if 1995 <= m.year <= 2010]
    val = [i for i, m in enumerate(league) if 2010 < m.year <= 2014]
    best, table = grid_elo(league, y, train, val, cfg)
    assert len(table) == 8 and best["val_loss"] == min(r["val_loss"] for r in table)
    best_lr, rows = grid_lr(gaps(league, best["k"], best["h"], 1500), y, train, val, cfg)
    assert best_lr == rows[0]
