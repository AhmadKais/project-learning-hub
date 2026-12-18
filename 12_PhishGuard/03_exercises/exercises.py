"""Exercises - write each function, then run: pytest test_exercises.py -k ex01 -v"""
import math
from collections import Counter


def ex01_real_host(url):
    """The host the browser goes to: after '://', before the first '/', after the LAST '@',
    without ':port', lowercase.  'http://paypal.com@Evil.ru:81/x' -> 'evil.ru'"""
    raise NotImplementedError


def ex02_registrable(host):
    """The last two labels, or three when the last two are co.uk, ac.il or com.au."""
    raise NotImplementedError


def ex03_is_ip(host):
    """True for four numbers 0..255 with dots: '10.0.0.1'. False for '1.2.3' or '300.1.1.1'."""
    raise NotImplementedError


def ex04_count_lure_words(url, words):
    """How many of the words appear in the lowercase URL."""
    raise NotImplementedError


def ex05_entropy(s):
    """-sum p*log2(p) over the different characters, rounded to 3 digits."""
    raise NotImplementedError


def ex06_split_by_domain(domains, test_share):
    """domains[i] is the domain of URL i. The first test_share of the SORTED different domains
    are the test domains. Return (train row numbers, test row numbers)."""
    raise NotImplementedError


def ex07_scale(column, mean, std):
    """(x - mean) / std for every x, rounded to 3 digits. A std of 0 counts as 1."""
    raise NotImplementedError


def ex08_sigmoid(z):
    """1 / (1 + e^-z), rounded to 4 digits."""
    raise NotImplementedError


def ex09_log_loss(y, p):
    """-[y log p + (1-y) log(1-p)], rounded to 4 digits."""
    raise NotImplementedError


def ex10_one_step(x, y, w, b, lr):
    """One gradient step for one URL. Return (new w rounded to 4 digits, new b rounded to 4)."""
    raise NotImplementedError


def ex11_gini(counts):
    """1 - sum of (count / total)^2, rounded to 3 digits.  [50, 50] -> 0.5"""
    raise NotImplementedError


def ex12_precision_recall(y, pred):
    """(precision, recall) of class 1, rounded to 3. Nothing predicted 1 -> precision 1.0."""
    raise NotImplementedError


def ex13_lowest_threshold(y, p, floor):
    """The LOWEST t in 0.00, 0.01 ... 1.00 whose precision is >= floor (1.0 if none)."""
    raise NotImplementedError


def ex14_top_reasons(names, weights, values, k):
    """contribution = weight * value. The k biggest by |contribution| as (name, rounded to 2)."""
    raise NotImplementedError
