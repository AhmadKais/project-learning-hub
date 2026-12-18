"""python -m pytest test_exercises.py -v   (test the solutions: set USE_SOLUTIONS=1)"""
import os

if os.environ.get("USE_SOLUTIONS"):
    import solutions as ex
else:
    import exercises as ex


def test_ex01():
    assert ex.ex01_real_host("http://paypal.com@Evil.ru:81/x") == "evil.ru"
    assert ex.ex01_real_host("https://www.bbc.co.uk/news") == "www.bbc.co.uk"
    assert ex.ex01_real_host("a@b@c.com/") == "c.com"


def test_ex02():
    assert ex.ex02_registrable("paypal.com.evil.ru") == "evil.ru"
    assert ex.ex02_registrable("www.bbc.co.uk") == "bbc.co.uk"


def test_ex03():
    assert ex.ex03_is_ip("10.0.0.1") and not ex.ex03_is_ip("1.2.3") and not ex.ex03_is_ip("300.1.1.1")


def test_ex04():
    assert ex.ex04_count_lure_words("http://a.ru/Verify/LOGIN", ["login", "verify", "bank"]) == 2


def test_ex05():
    assert ex.ex05_entropy("abab") == 1.0
    assert ex.ex05_entropy("paypal.com") == 2.922


def test_ex06():
    domains = ["b.com", "a.com", "b.com", "c.com"]
    assert ex.ex06_split_by_domain(domains, 0.34) == ([0, 2, 3], [1])


def test_ex07():
    assert ex.ex07_scale([1, 3, 5], 3, 2) == [-1.0, 0.0, 1.0]
    assert ex.ex07_scale([4, 4], 4, 0) == [0.0, 0.0]


def test_ex08():
    assert ex.ex08_sigmoid(0) == 0.5 and ex.ex08_sigmoid(-0.32) == 0.4207


def test_ex09():
    assert ex.ex09_log_loss(1, 0.4207) == 0.8658
    assert ex.ex09_log_loss(0, 0.9) == 2.3026


def test_ex10():
    assert ex.ex10_one_step([1.2, 0.0, 2.0], 1, [0.4, 1.1, -0.3], -0.2, 0.1) == \
        ([0.4695, 1.1, -0.1841], -0.1421)


def test_ex11():
    assert ex.ex11_gini([50, 50]) == 0.5 and ex.ex11_gini([40, 5]) == 0.198 and ex.ex11_gini([7, 0]) == 0


def test_ex12():
    assert ex.ex12_precision_recall([1, 1, 1, 0, 0], [1, 1, 0, 1, 0]) == (0.667, 0.667)


def test_ex13():
    y = [1, 1, 1, 0, 1, 0, 0, 0, 0, 0]
    p = [0.95, 0.9, 0.85, 0.8, 0.6, 0.4, 0.3, 0.2, 0.1, 0.05]
    assert ex.ex13_lowest_threshold(y, p, 0.90) == 0.81


def test_ex14():
    names = ["has_ip_host", "has_at_sign", "uses_https"]
    assert ex.ex14_top_reasons(names, [0.9, 0.5, -0.4], [2.0, 1.0, -2.5], 2) == \
        [("has_ip_host", 1.8), ("uses_https", 1.0)]
