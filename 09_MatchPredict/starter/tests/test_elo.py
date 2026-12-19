import math

import pytest

from ml.elo import EloRater, expected, logistic_loss
from tests.conftest import match


def test_expected():
    assert expected(0) == 0.5
    assert expected(400) == pytest.approx(10 / 11)
    assert expected(150) + expected(-150) == pytest.approx(1)


def test_elo_example():
    """The 5 matches worked out by hand in the book (K = 40, H = 100)."""
    r = EloRater(k=40, h=100)
    games = [match("A", "B", 2, 1), match("B", "C", 0, 0), match("C", "A", 1, 3, neutral=True),
             match("A", "C", 0, 0), match("B", "A", 1, 0, neutral=True)]
    ds = r.run(games)
    assert ds[0] == 100 and ds[1] == pytest.approx(85.603, abs=1e-3)
    assert r.rating("A") == pytest.approx(1503.208, abs=1e-3)
    assert r.rating("B") == pytest.approx(1503.349, abs=1e-3)
    assert r.rating("C") == pytest.approx(1493.442, abs=1e-3)


def test_elo_zero_sum():
    r = EloRater(k=60, h=100)
    r.run([match("A", "B", 3, 0), match("C", "A", 1, 1), match("B", "C", 0, 2, neutral=True)])
    assert sum(r.ratings.values()) == pytest.approx(3 * 1500)


def test_no_future():
    """d of a match must not change when its result, or a later match, changes."""
    before = [match("A", "B", 1, 0), match("B", "C", 2, 2)]
    d1 = EloRater().run(before + [match("A", "C", 5, 0), match("C", "B", 0, 1)])
    d2 = EloRater().run(before + [match("A", "C", 0, 5), match("C", "B", 7, 0)])
    assert d1[:3] == d2[:3]


def test_k_by_importance():
    imp = {"FIFA World Cup": 2.0, "continental": 1, "qualification": 1, "Friendly": 0.5, "other": 1}
    r = EloRater(k=40, h=0, importance=imp)
    r.update(match("A", "B", 1, 0, tournament="Friendly"))
    r.update(match("C", "D", 1, 0, tournament="FIFA World Cup"))
    assert r.rating("C") - 1500 == pytest.approx(4 * (r.rating("A") - 1500))


def test_elo_update_is_a_gradient_step():
    """dLoss/dR_home = -(ln 10 / 400) (S - E): the Elo change is a step against the gradient."""
    d, s, eps = 120.0, 1.0, 1e-4
    grad = (logistic_loss(d + eps, s) - logistic_loss(d - eps, s)) / (2 * eps)
    assert grad == pytest.approx(-(math.log(10) / 400) * (s - expected(d)), rel=1e-6)


def test_top():
    r = EloRater()
    r.ratings = {"A": 1600, "B": 1700, "C": 1400}
    assert [t for t, _ in r.top(2)] == ["B", "A"]


def test_history_rows_match_the_ratings_table():
    history = []
    EloRater(k=40, h=0).run([match("A", "B", 1, 0, date="2001-02-03")], history)
    assert history == [("A", "2001-02-03", 1520.0), ("B", "2001-02-03", 1480.0)]
