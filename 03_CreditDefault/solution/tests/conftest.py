import types

import numpy as np
import pytest

import config


def make_customers(n=600, seed=0):
    """Fake customers in config.FIELDS order. Late payments (PAY_0) and a full card raise the risk."""
    rng = np.random.default_rng(seed)
    limit = rng.choice([20000, 50000, 100000, 200000], n)
    pay = np.clip(rng.poisson(0.6, (n, 6)) - 1, -2, 8)
    bills = (limit[:, None] * rng.uniform(0, 1, (n, 6))).round()
    bills[:5, 0] = -500                                   # a few credits (negative bills)
    paid = (bills * rng.uniform(0, 0.3, (n, 6))).clip(0).round()
    X = np.column_stack([limit, rng.integers(1, 3, n), rng.integers(0, 4, n), rng.integers(0, 3, n),
                         rng.integers(21, 70, n), pay, bills, paid]).astype(float)
    score = 1.2 * pay[:, 0] + 0.5 * pay[:, 1] + 1.5 * bills[:, 0] / limit - 1.5 + rng.normal(0, 0.8, n)
    y = (score > 0).astype(int)
    return X, y


def write_csv(path, X, y=None):
    header = ["ID"] + config.FIELDS + (["DEFAULT"] if y is not None else [])
    lines = [",".join(header)]
    for i, row in enumerate(X):
        lines.append(",".join([str(i + 1)] + [str(int(v)) for v in row] + ([str(int(y[i]))] if y is not None else [])))
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return path


def customer(**change):
    """One customer as the server gets it: a dict of the 23 fields."""
    d = dict(zip(config.FIELDS, [50000, 1, 2, 2, 31, 2, 2, 0, 0, 0, 0, 48200, 47100, 45900, 30500, 29800, 29100,
                                 0, 1000, 1500, 1200, 1100, 1000]))
    d.update(change)
    return d


@pytest.fixture
def cfg(tmp_path):
    c = types.SimpleNamespace(**{k: getattr(config, k) for k in dir(config) if k.isupper()})
    c.LOG_EPOCHS, c.NET_EPOCHS, c.LOG_PATIENCE, c.PATIENCE = 300, 40, 20, 8
    c.LRS, c.LAMBDAS, c.HIDDEN, c.NET_LRS = [0.5, 1.0], [0.0], [4, 8], [0.05]
    c.TRAIN_DB, c.SERVER_DB = tmp_path / "t.db", tmp_path / "s.db"
    c.BUNDLE_DIR, c.SERVER_BUNDLE = tmp_path / "b" / "current", tmp_path / "b" / "server"
    return c


@pytest.fixture
def customers():
    return make_customers()


@pytest.fixture
def bundle_dir(cfg, customers, tmp_path):
    from ml.bundle import save_bundle
    from ml.pipeline import Data, train_both
    cfg.DATA_CSV = write_csv(tmp_path / "c.csv", *customers)
    data = Data(cfg)
    run = train_both(data, cfg, {"trend": True, "sensitive": False, "lr": 1.0, "lam": 0.0, "hidden": 8,
                                 "net_lr": 0.05})
    return save_bundle(cfg.BUNDLE_DIR, run["pre"], run["logistic"], run["network"], run["main"], run["threshold"],
                       cfg)


@pytest.fixture(scope="session")
def cert(tmp_path_factory):
    """A throw-away certificate for the server tests."""
    from make_cert import make_cert
    folder = tmp_path_factory.mktemp("cert")
    make_cert(folder / "c.pem", folder / "k.pem")
    return folder / "c.pem"
