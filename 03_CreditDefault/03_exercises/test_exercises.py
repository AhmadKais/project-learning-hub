"""python -m pytest test_exercises.py -v   (test the solutions: set USE_SOLUTIONS=1)"""
import os

import pytest

if os.environ.get("USE_SOLUTIONS"):
    import solutions as ex
else:
    import exercises as ex

Y5, P5 = [1, 1, 0, 1, 0], [0.9, 0.6, 0.45, 0.35, 0.05]


def test_ex01():
    assert ex.ex01_default_rate([0, 1, 0, 0]) == 0.25
    assert ex.ex01_default_rate([1, 0, 0]) == 0.333


def test_ex02():
    assert [ex.ex02_clean_education(c) for c in (0, 1, 2, 3, 4, 5, 6)] == [0, 1, 2, 3, 0, 0, 0]


def test_ex03():
    assert ex.ex03_rate_by_group([2, 0, 2, 1, 2], [1, 0, 1, 0, 0]) == {2: (3, 0.667), 0: (1, 0.0), 1: (1, 0.0)}


def test_ex04():
    assert [ex.ex04_signed_log(x) for x in (0, 9, 999, -9, -590)] == [0, 2.303, 6.908, -2.303, -6.382]


def test_ex05():
    assert ex.ex05_one_hot(2, [1, 2, 3, 0]) == [0, 1, 0, 0]
    assert ex.ex05_one_hot(5, [1, 2, 3, 0]) == [0, 0, 0, 0]


def test_ex06():
    assert ex.ex06_trend([3, 0, 0, 0, 0, 0]) == (3.0, 1)
    assert ex.ex06_trend([0, 0, 2, 2, 2, 2]) == (-1.6, 4)
    assert ex.ex06_trend([-1, -1, -2, -1, -1, -1]) == (0.2, 0)


def test_ex07():
    assert [ex.ex07_sigmoid(z) for z in (0, 1, -3, 1000, -1000)] == [0.5, 0.7311, 0.0474, 1.0, 0.0]


def test_ex08():
    assert ex.ex08_logistic_step([1, 2], [0.5, -0.25], 0, 1, 0.1) == ([0.55, -0.15], 0.05)
    assert ex.ex08_logistic_step([1, 2], [0.55, -0.15], 0.05, 1, 0.1) == ([0.5926, -0.0649], 0.0926)


def test_ex09():
    assert ex.ex09_auc([0, 0, 1, 1], [0.1, 0.4, 0.35, 0.8]) == 0.75
    assert ex.ex09_auc([0, 1, 0, 1], [0.5, 0.5, 0.5, 0.5]) == 0.5
    assert ex.ex09_auc([1, 1], [0.2, 0.9]) == 0.5


def test_ex10():
    assert ex.ex10_precision_recall([1, 1, 0, 0, 1], [0.9, 0.4, 0.6, 0.1, 0.7], 0.5) == (0.667, 0.667)
    assert ex.ex10_precision_recall([1, 0], [0.2, 0.1], 0.5) == (0.0, 0.0)


@pytest.mark.parametrize("t, want", [(0.1, 40), (0.3, 40), (0.4, 80), (0.5, 70), (0.95, 150)])
def test_ex11(t, want):
    assert ex.ex11_cost(Y5, P5, t, 10, 50) == want


def test_ex12():
    assert ex.ex12_pick_threshold(Y5, P5, [0.1, 0.3, 0.4, 0.5], 10, 50) == 0.3
    assert ex.ex12_pick_threshold(Y5, P5, [0.1, 0.3, 0.4, 0.5, 0.95], 10, 5) == 0.95


def test_ex13():
    assert ex.ex13_fpr_fnr(Y5, P5, 0.4) == (0.5, 0.333)
    assert ex.ex13_fpr_fnr([1, 1], [0.9, 0.8], 0.5) == (0.0, 0.0)


def test_ex14():
    names = ["months_late", "LIMIT_BAL", "PAY_0", "PAY_AMT1"]
    assert ex.ex14_top_reasons(names, [0.7, -0.15, 0.1, -0.08], [1.5, -2.0, 0.5, 1.0], 3) == \
        ["months_late", "LIMIT_BAL", "PAY_0"]
    assert ex.ex14_top_reasons(names, [0.7, -0.15, 0.1, -0.08], [-1, 1, -1, 1], 3) == []
