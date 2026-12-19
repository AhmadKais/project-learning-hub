"""python -m pytest test_exercises.py -v   (test the solutions: set USE_SOLUTIONS=1)"""
import os

import pytest

if os.environ.get("USE_SOLUTIONS"):
    import solutions as ex
else:
    import exercises as ex


def test_ex01():
    assert [ex.ex01_outcome(2, 1), ex.ex01_outcome(1, 1), ex.ex01_outcome(0, 3)] == [0, 1, 2]


def test_ex02():
    assert ex.ex02_unify(["Yugoslavia", "Spain", "Czechoslovakia"],
                         {"Yugoslavia": "Serbia", "Czechoslovakia": "Czech Republic"}) == \
        ["Serbia", "Spain", "Czech Republic"]


def test_ex03():
    years = [1990, 1995, 2010, 2015, 2016, 2019, 2020, 2024]
    assert ex.ex03_split_by_year(years, 1995, 2015, 2019) == ([1, 2, 3], [4, 5], [6, 7])


def test_ex04():
    assert [ex.ex04_expected(d) for d in (0, 100, 400, -400)] == [0.5, 0.6401, 0.9091, 0.0909]


def test_ex05():
    assert ex.ex05_elo_update(1500, 1500, 2, 1, 40, 100, False) == (1514.397, 1485.603)
    assert ex.ex05_elo_update(1800, 1500, 0, 1, 40, 100, False) == (1763.636, 1536.364)
    assert ex.ex05_elo_update(1600, 1600, 1, 1, 40, 100, True) == (1600.0, 1600.0)


def test_ex06():
    games = [("A", "B", 2, 1, False), ("B", "C", 0, 0, False), ("C", "A", 1, 3, True),
             ("A", "C", 0, 0, False), ("B", "A", 1, 0, True)]
    assert ex.ex06_run_elo(games, 40, 100) == {"A": 1503.208, "B": 1503.349, "C": 1493.442}


def test_ex07():
    assert ex.ex07_softmax([1, 2, 3]) == [0.09, 0.2447, 0.6652]
    assert ex.ex07_softmax([1000, 1000, 0]) == [0.5, 0.5, 0.0]


def test_ex08():
    assert ex.ex08_cross_entropy([0.5, 0.3, 0.2], 0) == 0.6931
    assert ex.ex08_cross_entropy([0.1, 0.1, 0.8], 1) == 2.3026


def test_ex09():
    assert ex.ex09_softmax_grad([0.5, 0.3, 0.2], 0) == [-0.5, 0.3, 0.2]
    assert ex.ex09_softmax_grad([0.2, 0.3, 0.5], 1) == [0.2, -0.7, 0.5]


def test_ex10():
    assert ex.ex10_log_loss([[1 / 3] * 3] * 4, [0, 1, 2, 0]) == 1.0986
    assert ex.ex10_log_loss([[0.5, 0.3, 0.2], [0.1, 0.1, 0.8]], [0, 2]) == 0.4581


def test_ex11():
    assert ex.ex11_brier([[0.5, 0.3, 0.2]], [0]) == 0.38
    assert ex.ex11_brier([[1, 0, 0], [0, 0, 1]], [0, 0]) == 1.0


def test_ex12():
    rows = ex.ex12_calibration([0.05, 0.08, 0.55, 0.95, 1.0], [0, 1, 1, 1, 1], 10)
    assert rows == [(2, 0.065, 0.5), (1, 0.55, 1.0), (2, 0.975, 1.0)]


def test_ex13():
    results = [("A", "B", 1, 0), ("C", "D", 2, 2), ("A", "C", 0, 1), ("B", "D", 3, 0), ("A", "D", 1, 1), ("B", "C", 0, 0)]
    assert ex.ex13_group_table(results) == ["C", "A", "B", "D"]


@pytest.mark.parametrize("r, want", [(0.0, 0), (0.44, 0), (0.45, 1), (0.69, 1), (0.7, 2), (0.999, 2)])
def test_ex14(r, want):
    assert ex.ex14_pick_outcome([0.45, 0.25, 0.3], r) == want
