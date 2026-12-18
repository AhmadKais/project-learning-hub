"""python -m pytest test_exercises.py -v   (test the solutions: set USE_SOLUTIONS=1)"""
import os

if os.environ.get("USE_SOLUTIONS"):
    import solutions as ex
else:
    import exercises as ex


def test_ex01():
    lines = ["ham\thi", "spam\tWIN", "ham\thi", "ham\tok"]
    assert ex.ex01_remove_duplicates(lines) == (["hi", "WIN", "ok"], ["ham", "spam", "ham"])


def test_ex02():
    labels = ["ham"] * 8 + ["spam"] * 2
    a, b = ex.ex02_stratified_split(labels, 0.5, 1)
    assert sorted(a + b) == list(range(10))
    assert sum(labels[i] == "spam" for i in a) == 1 and len(a) == 5
    assert ex.ex02_stratified_split(labels, 0.5, 1) == (a, b)


def test_ex03():
    assert ex.ex03_caps_ratio("WIN now") == 0.5
    assert ex.ex03_caps_ratio("123 !!") == 0.0


def test_ex04():
    assert ex.ex04_replace_urls("go to http://bit.ly/x7 or www.win.com now") == \
        "go to URLTOKEN or URLTOKEN now"


def test_ex05():
    assert ex.ex05_tokens("Win a FREE prize, ok?", {"a"}) == ["win", "free", "prize"]


def test_ex06():
    assert ex.ex06_bigrams(["click", "here", "now"]) == ["click_here", "here_now"]
    assert ex.ex06_bigrams(["one"]) == []


def test_ex07():
    docs = [["win", "free", "prize"], ["free", "lunch", "today"], ["call", "win", "cash"],
            ["lunch", "today", "meet"]]
    idf = ex.ex07_idf(docs)
    assert idf["free"] == 1.288 and idf["prize"] == 1.693


def test_ex08():
    assert ex.ex08_l2_normalise([3, 4]) == [0.6, 0.8]
    assert ex.ex08_l2_normalise([0, 0]) == [0, 0]


def test_ex09():
    assert ex.ex09_laplace({"free": 3, "win": 2, "lunch": 0, "meet": 0}, 1) == \
        {"free": 0.444, "win": 0.333, "lunch": 0.111, "meet": 0.111}


def test_ex10():
    spam = {"free": 4 / 9, "win": 3 / 9}
    ham = {"free": 2 / 10, "win": 1 / 10}
    assert ex.ex10_nb_spam_probability(["free", "win"], spam, ham, 0.5) == 0.881
    assert ex.ex10_nb_spam_probability(["win"] * 300, spam, ham, 0.5) == 1.0  # no underflow


def test_ex11():
    assert ex.ex11_logreg_step([0.6, 0.8, 0.0], 1, [0.5, -0.3, 0.2], -0.4, 0.5) == \
        ([0.6753, -0.0663, 0.2], -0.1079)


def test_ex12():
    assert ex.ex12_precision_recall([1, 1, 1, 0, 0], [1, 1, 0, 1, 0]) == (0.667, 0.667)
    assert ex.ex12_precision_recall([1, 0], [0, 0]) == (1.0, 0.0)


def test_ex13():
    y = [1, 1, 1, 1, 0, 0, 0, 0]
    p = [0.95, 0.9, 0.8, 0.6, 0.7, 0.3, 0.2, 0.1]
    assert ex.ex13_choose_threshold(y, p, 0.98) == 0.71
    assert ex.ex13_choose_threshold([1, 0], [0.6, 0.99], 0.98) is None


def test_ex14():
    assert ex.ex14_mean_std([0.93, 0.94, 0.92, 0.95, 0.91]) == (0.93, 0.014)
