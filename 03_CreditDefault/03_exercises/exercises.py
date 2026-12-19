"""Exercises - write each function, then run: pytest test_exercises.py -k ex01 -v"""
import math


def ex01_default_rate(ys):
    """The share of 1s in ys, rounded to 3.  [0, 1, 0, 0] -> 0.25"""
    raise NotImplementedError


def ex02_clean_education(code):
    """1, 2, 3 stay; any other code (0, 4, 5, 6) becomes 0 = "other"."""
    raise NotImplementedError


def ex03_rate_by_group(values, ys):
    """{value: (how many customers, default rate rounded to 3)}.  [1, 1, 2], [1, 0, 0] -> {1: (2, 0.5), 2: (1, 0.0)}"""
    raise NotImplementedError


def ex04_signed_log(x):
    """sign(x) * ln(1 + |x|), rounded to 3.  -9 -> -2.303"""
    raise NotImplementedError


def ex05_one_hot(code, codes):
    """A list with 1 where code == codes[i], else 0.  2, [1, 2, 3, 0] -> [0, 1, 0, 0]"""
    raise NotImplementedError


def ex06_trend(pays):
    """pays = the 6 statuses, now first. (pays[0] - mean of the other 5 rounded to 3, how many are > 0)."""
    raise NotImplementedError


def ex07_sigmoid(z):
    """1 / (1 + e^-z), with z clipped to -30..30, rounded to 4."""
    raise NotImplementedError


def ex08_logistic_step(x, w, b, y, lr):
    """One gradient step for one customer: p = sigmoid(x.w + b), e = p - y, w - lr*e*x, b - lr*e. Return (new w rounded to 4, new b rounded to 4)."""
    raise NotImplementedError


def ex09_auc(ys, ps):
    """Over all (defaulter, payer) pairs: 1 if the defaulter's p is higher, 0.5 if equal. The mean, rounded to 4. Only one class -> 0.5."""
    raise NotImplementedError


def ex10_precision_recall(ys, ps, t):
    """Called = p >= t. (precision, recall) rounded to 3; 0.0 when the bottom is 0."""
    raise NotImplementedError


def ex11_cost(ys, ps, t, call, miss):
    """Everyone with p >= t is called (call each); every defaulter with p < t costs miss."""
    raise NotImplementedError


def ex12_pick_threshold(ys, ps, grid, call, miss):
    """The t in grid with the lowest cost; on a tie the HIGHER t."""
    raise NotImplementedError


def ex13_fpr_fnr(ys, ps, t):
    """FPR = payers called / all payers, FNR = defaulters missed / all defaulters. Rounded to 3; 0.0 when the bottom is 0."""
    raise NotImplementedError


def ex14_top_reasons(names, weights, values, k):
    """contribution = weight * value. The names of the k biggest POSITIVE contributions, biggest first."""
    raise NotImplementedError
