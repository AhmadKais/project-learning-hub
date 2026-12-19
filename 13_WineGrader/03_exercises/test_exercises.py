"""python -m pytest test_exercises.py -v   (test the solutions: set USE_SOLUTIONS=1)"""
import os

if os.environ.get("USE_SOLUTIONS"):
    import solutions as ex
else:
    import exercises as ex


def test_ex01():
    assert [ex.ex01_grade(q) for q in [3, 5, 6, 7, 9]] == ["low", "low", "medium", "high", "high"]


def test_ex02():
    assert ex.ex02_find_copies([[1, 2], [3, 4], [1, 2], [3, 4], [1, 2]]) == [-1, -1, 0, 1, 0]


def test_ex03():
    assert ex.ex03_zscore([9, 10, 11]) == [-1.225, 0.0, 1.225]
    assert ex.ex03_zscore([5, 5]) == [0.0, 0.0]


def test_ex04():
    assert ex.ex04_minmax([0.05, 0.1, 0.61]) == [0.0, 0.089, 1.0]


def test_ex05():
    assert ex.ex05_minkowski([1, 2, 3], [4, 6, 3], [1, 1, 1], 2) == 5.0
    assert ex.ex05_minkowski([1, 2, 3], [4, 6, 3], [0, 1, 1], 1) == 4.0


def test_ex06():
    wines = [[0, 0], [3, 0], [1, 0], [1, 0], [0, 2]]
    assert ex.ex06_k_nearest(wines, [0, 0], 4) == [0, 2, 3, 4]


def test_ex07():
    prior = {"low": 0.4, "medium": 0.4, "high": 0.2}
    assert ex.ex07_vote([(0.1, "high"), (0.9, "medium"), (1.0, "medium")], prior, 0) == ("high", 0.826)
    assert ex.ex07_vote([(1.0, "medium"), (1.0, "medium"), (1.0, "high")], prior, 1) == ("medium", 0.5)


def test_ex08():
    true = ["low", "low", "medium", "medium", "high", "high"]
    pred = ["low", "medium", "medium", "medium", "high", "low"]
    assert ex.ex08_f1_scores(true, pred) == {"low": 0.5, "medium": 0.8, "high": 0.667, "macro": 0.656}


def test_ex09():
    assert ex.ex09_deal_folds(["a", "b", "a", "a", "b", "a"], 3) == [0, 0, 1, 2, 1, 0]


def test_ex10():
    assert ex.ex10_kd_gap([10.2, 0.5], 11, 0, [1, 1], 1) == 0.8
    assert ex.ex10_kd_gap([10.2, 0.5], 11, 0, [2, 1], 2) == 1.28


def test_ex11():
    heap = []
    for dist, row in [(3.0, 0), (1.0, 1), (2.0, 2), (1.0, 3), (0.5, 4)]:
        best = ex.ex11_keep_k_best(heap, 3, dist, row)
    assert best == [(0.5, 4), (1.0, 1), (1.0, 3)]


def test_ex12():
    assert ex.ex12_update_distance([[1.0, 2.0]], 1, 0, [[0.5, -2.0]], 1) == [[0.5, 0.0]]
    assert ex.ex12_update_distance([[1.0, 2.0]], 1, 2, [[0.5, -2.0]], 2) == [[1.25, 6.0]]


def test_ex13():
    assert ex.ex13_softmax([2.6, 1.1, 0.3]) == [0.756, 0.169, 0.076]
    assert ex.ex13_softmax([1000, 1000, 0]) == [0.5, 0.5, 0.0]


def test_ex14():
    labels = ["low"] * 37 + ["medium"] * 44 + ["high"] * 19
    assert ex.ex14_class_weights(labels) == {"high": 1.754, "low": 0.901, "medium": 0.758}
