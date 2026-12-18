"""python -m pytest test_exercises.py -v   (test the solutions: set USE_SOLUTIONS=1)"""
import math
import os

import pytest

if os.environ.get("USE_SOLUTIONS"):
    import solutions as ex
else:
    import exercises as ex


def test_ex01():
    assert ex.ex01_year_month(2016, "March") == 201603
    assert ex.ex01_year_month(2017, "December") == 201712


def test_ex02():
    assert ex.ex02_cancel_rate(["a", "a", "b"], [1, 0, 1]) == {"a": 0.5, "b": 1.0}


def test_ex03():
    assert ex.ex03_one_column_accuracy(["x", "x", "y", "y"], [1, 1, 0, 0]) == 1.0
    assert ex.ex03_one_column_accuracy(["x", "x", "x", "x"], [1, 0, 0, 0]) == 0.75


def test_ex04():
    assert ex.ex04_log1p([0, 9, 99, 737, -5]) == [0.0, 2.3, 4.61, 6.6, 0.0]


def test_ex05():
    assert ex.ex05_rare_to_other(["PRT", "PRT", "ISL", "GBR", "GBR"], 2) == \
        ["PRT", "PRT", "other", "GBR", "GBR"]


def test_ex06():
    assert ex.ex06_one_hot("Non Refund", ["No Deposit", "Non Refund", "Refundable"]) == [0, 1, 0]
    assert ex.ex06_one_hot("new", ["a", "b"]) == [0, 0]


def test_ex07():
    assert ex.ex07_scale([1, 3, 5], 3, 2) == [-1, 0, 1]
    assert ex.ex07_scale([4, 4], 4, 0) == [0, 0]


def test_ex08():
    assert ex.ex08_sigmoid(0) == 0.5
    assert round(ex.ex08_sigmoid(2), 3) == 0.881
    assert ex.ex08_sigmoid(-1000) >= 0


def test_ex09():
    assert round(ex.ex09_cross_entropy(1, 1 / (1 + math.exp(-0.5))), 4) == 0.4741
    assert ex.ex09_cross_entropy(1, 0) < 30


def test_ex10():
    w, b = ex.ex10_logistic_step([0.8, -0.5], -0.2, [1.5, 1.0], 1, 0.1)
    assert [round(v, 4) for v in w] == [0.8566, -0.4622]
    assert round(b, 4) == -0.1622


def test_ex11():
    assert ex.ex11_auc_pairs([0, 0, 1, 1], [0.1, 0.4, 0.35, 0.8]) == 0.75
    assert ex.ex11_auc_pairs([0, 1], [0.5, 0.5]) == 0.5


def test_ex12():
    answers, risks = [1, 1, 0, 0], [0.9, 0.2, 0.7, 0.1]
    assert ex.ex12_threshold_cost(answers, risks, 0.5, 100, 300) == 400
    assert ex.ex12_threshold_cost(answers, risks, 0.95, 100, 300) == 200


def test_ex13():
    assert ex.ex13_expected_cancellations([0.998, 0.656, 0.269, 0.21, 0.197]) == 2.3


@pytest.mark.parametrize("a,expected", [([1.0, 0.0], [0.7311, 0.0]), ([2, 3], [0.7311, -0.7311])])
def test_ex14(a, expected):
    got = ex.ex14_relu_backward(0.7311, [1, -1], a)
    assert all(math.isclose(g, e, abs_tol=1e-9) for g, e in zip(got, expected))
