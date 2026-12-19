import types

import numpy as np
import pytest

import config
from ml.matches import Match

HEADER = "date,home_team,away_team,home_score,away_score,tournament,city,country,neutral\n"


def match(home, away, hg, ag, neutral=False, date="2000-01-01", tournament="Friendly"):
    return Match(date, home, away, hg, ag, tournament, neutral)


def write_csv(path, lines):
    path.write_text(HEADER + "\n".join(lines) + "\n", encoding="utf-8")
    return path


def fake_league(n_years=30, seed=0):
    """Eight teams with a true strength; the stronger one wins more. One match a week from 1990."""
    rng = np.random.default_rng(seed)
    strength = {"Red": 2.0, "Blue": 1.0, "Green": 0.5, "White": 0.3, "Gold": 0.0, "Grey": -0.5, "Black": -1.0,
                "Pink": -1.5}
    teams, out = list(strength), []
    for week in range(n_years * 52):
        h, a = rng.choice(teams, 2, replace=False)
        gap = strength[h] - strength[a] + 0.3
        p = np.array([np.exp(gap), 1.0, np.exp(-gap)])
        r = rng.choice(3, p=p / p.sum())
        year, day = 1990 + week // 52, week % 52 * 7 % 365 + 1
        date = f"{year}-{1 + day // 31 % 12:02d}-{1 + day % 28:02d}"
        out.append(match(h, a, *[(2, 0), (1, 1), (0, 2)][r], date=date, tournament="UEFA Euro qualification"))
    return sorted(out, key=lambda m: m.date)


@pytest.fixture
def cfg(tmp_path):
    c = types.SimpleNamespace(**{k: getattr(config, k) for k in dir(config) if k.isupper()})
    c.KS, c.HS, c.LRS, c.EPOCHS, c.PATIENCE = [20, 40], [0, 100], [1.0], 400, 20
    c.FIRST_YEAR, c.TRAIN_END, c.VAL_END = 1995, 2010, 2014
    c.TRAIN_DB, c.SERVER_DB = tmp_path / "t.db", tmp_path / "s.db"
    c.BUNDLE_DIR, c.SERVER_BUNDLE = tmp_path / "b" / "current", tmp_path / "b" / "server"
    c.SIM_RUNS = 500
    return c


@pytest.fixture
def league():
    return fake_league()


@pytest.fixture
def bundle_dir(cfg, league):
    from ml.bundle import save_bundle
    from ml.elo import EloRater
    from ml.models import EloSoftmaxModel
    rater = EloRater(40, 100)
    d = np.array(rater.run(league))
    y = np.array([m.outcome for m in league])
    model = EloSoftmaxModel(1.0, 300, 20).fit(d[:1000], y[:1000], d[1000:], y[1000:])
    return save_bundle(cfg.BUNDLE_DIR, rater, model.net, cfg, {"Red": "Europe"})


@pytest.fixture(scope="session")
def cert(tmp_path_factory):
    """A throw-away certificate for the server tests."""
    from make_cert import make_cert
    folder = tmp_path_factory.mktemp("cert")
    make_cert(folder / "c.pem", folder / "k.pem")
    return folder / "c.pem"
