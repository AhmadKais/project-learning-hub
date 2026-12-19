"""python -m pytest test_exercises.py -v   (test the solutions: set USE_SOLUTIONS=1)"""
import os

if os.environ.get("USE_SOLUTIONS"):
    import solutions as ex
else:
    import exercises as ex

G = [[2, 1], [1, 2]]


def test_ex01():
    assert ex.ex01_flatten([[1, 2], [3, 4]]) == [1, 2, 3, 4]


def test_ex02():
    assert ex.ex02_split_counts(10, (6, 2)) == {"train": 6, "val": 2, "test": 2}


def test_ex03():
    assert ex.ex03_mean_face([[1, 2, 3, 4], [2, 2, 3, 3], [4, 3, 2, 1]]) == [2.333, 2.333, 2.667, 2.667]


def test_ex04():
    assert ex.ex04_dot([1, 2, 3], [4, 5, 6]) == 32


def test_ex05():
    assert ex.ex05_power_step(G, [1, 0]) == [0.8944, 0.4472]
    assert ex.ex05_power_step(G, [0.8944, 0.4472]) == [0.7809, 0.6247]


def test_ex06():
    assert ex.ex06_rayleigh(G, [0.8944, 0.4472]) == 2.7998
    assert ex.ex06_rayleigh(G, [0.7071, 0.7071]) == 2.9999


def test_ex07():
    assert ex.ex07_deflate(G, 3, [0.7071, 0.7071]) == [[0.5, -0.5], [-0.5, 0.5]]


def test_ex08():
    assert ex.ex08_project([4, 3, 2, 1], [2.3333, 2.3333, 2.6667, 2.6667], [0.665, 0.241, -0.241, -0.665]) == 2.5381


def test_ex09():
    assert ex.ex09_recon_error([1, 2, 3, 4], [1, 2, 3, 2]) == 1.0


def test_ex10():
    assert ex.ex10_softmax([2.6, 1.1, 0.3]) == [0.7556, 0.1686, 0.0758]
    assert ex.ex10_softmax([1000, 1000]) == [0.5, 0.5]


def test_ex11():
    assert ex.ex11_cross_entropy([0.7556, 0.1686, 0.0758], 0) == 0.2802


def test_ex12():
    assert ex.ex12_score_gradient([0.7556, 0.1686, 0.0758], 0) == [-0.2444, 0.1686, 0.0758]


def test_ex13():
    names = ["dana", "omer", "lin"]
    assert ex.ex13_decide(0.06, [0.9, 0.05, 0.05], names, 0.05, 0.37) == "not_a_face"
    assert ex.ex13_decide(0.01, [0.3, 0.35, 0.35], names, 0.05, 0.37) == "unknown"
    assert ex.ex13_decide(0.01, [0.1, 0.8, 0.1], names, 0.05, 0.37) == "omer"


def test_ex14():
    assert ex.ex14_rates([0.9, 0.8, 0.3, 0.6], [0.2, 0.4, 0.1], 0.35) == (0.75, 0.667)
