import types

import numpy as np
import pytest

import config


def make_wines(n=300, seed=0):
    """Fake wines: grade depends on alcohol (col 10) and volatile acidity (col 1); the rest is noise."""
    rng = np.random.default_rng(seed)
    X = rng.normal(size=(n, 12))
    X[:, 11] = rng.integers(0, 2, n)
    score = X[:, 10] - X[:, 1] + rng.normal(0, 0.4, n)
    y = np.digitize(score, [-0.4, 0.8])
    return X, y


@pytest.fixture
def cfg(tmp_path):
    c = types.SimpleNamespace(**{k: getattr(config, k) for k in dir(config) if k.isupper()})
    c.KS, c.INNER_FOLDS, c.OUTER_FOLDS = [1, 3, 5, 7], 3, 3
    c.SCALINGS, c.ALPHAS, c.MAX_ROUNDS = ["zscore"], [0, 1], 3
    c.EPOCHS, c.HIDDEN, c.NET_LRS, c.DROPOUTS = 40, [8], [0.1], [0]
    c.TRAIN_DB, c.SERVER_DB = tmp_path / "t.db", tmp_path / "s.db"
    c.BUNDLE_DIR, c.SERVER_BUNDLE = tmp_path / "b" / "current", tmp_path / "b" / "server"
    return c


@pytest.fixture
def wines():
    return make_wines()


def real_wine(**change):
    values = dict(zip(config.FEATURES, [7.4, 0.7, 0.0, 1.9, 0.076, 11, 34, 0.9978, 3.51, 0.56, 9.4, 1]))
    values.update(change)
    return [values[f] for f in config.FEATURES]


@pytest.fixture
def bundle_dir(cfg):
    from ml.bundle import save_bundle
    from ml.scaler import StandardScaler
    rng = np.random.default_rng(1)
    X = np.column_stack([rng.uniform(lo, hi, 200) for lo, hi in
                         [(4, 15), (0.1, 1.2), (0, 1), (1, 20), (0.01, 0.2), (2, 70), (10, 250),
                          (0.99, 1.003), (2.8, 3.8), (0.3, 1.2), (8, 14), (0, 1)]])
    X[:, 11] = X[:, 11].round()
    y = np.digitize(X[:, 10], [10, 12])
    s = StandardScaler().fit(X)
    params = {"k": 5, "p": 1, "alpha": 0.5}
    return save_bundle(cfg.BUNDLE_DIR, s, s.transform(X), y, np.arange(1, 201), params, np.ones(12), cfg)
