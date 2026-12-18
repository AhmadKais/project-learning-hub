"""Exercises - write each function, then run: pytest test_exercises.py -k ex01 -v"""
import math

MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August",
          "September", "October", "November", "December"]


def ex01_year_month(year, month_name):
    """2016 and 'March' -> 201603. Use MONTHS."""
    raise NotImplementedError


def ex02_cancel_rate(values, answers):
    """For every value: cancelled / all. values=['a','a','b'], answers=[1,0,1] -> {'a': 0.5, 'b': 1.0}"""
    raise NotImplementedError


def ex03_one_column_accuracy(values, answers):
    """Guess 'cancelled' when the rate of the value is >= 0.5. Return how often the guess is right."""
    raise NotImplementedError


def ex04_log1p(numbers):
    """log(1 + x) of every number (negative -> 0), rounded to 2 digits."""
    raise NotImplementedError


def ex05_rare_to_other(values, min_count):
    """Values that appear fewer than min_count times become 'other'."""
    raise NotImplementedError


def ex06_one_hot(value, categories):
    """'B' with categories ['A','B','C'] -> [0, 1, 0]"""
    raise NotImplementedError


def ex07_scale(column, train_mean, train_std):
    """(x - mean) / std for every x. A std of 0 counts as 1."""
    raise NotImplementedError


def ex08_sigmoid(z):
    """1 / (1 + e^-z). Clip z to [-30, 30] first."""
    raise NotImplementedError


def ex09_cross_entropy(y, p):
    """-(y log p + (1-y) log(1-p)). Keep p away from 0 and 1 (1e-12)."""
    raise NotImplementedError


def ex10_logistic_step(w, b, x, y, lr):
    """One gradient step for ONE booking. Return (new_w, new_b)."""
    raise NotImplementedError


def ex11_auc_pairs(answers, risks):
    """Every (cancelled, kept) pair: 1 if the cancelled one has the higher risk, 0.5 if equal. Return the average."""
    raise NotImplementedError


def ex12_threshold_cost(answers, risks, t, room_price, compensation):
    """Missed cancellation (answer 1, risk < t) costs room_price; false alarm (answer 0, risk >= t) costs compensation."""
    raise NotImplementedError


def ex13_expected_cancellations(risks):
    """The sum of the risks, rounded to 1 digit."""
    raise NotImplementedError


def ex14_relu_backward(error, w2, hidden_before_relu):
    """dh = error * w2[j] where the hidden value before ReLU was > 0, else 0."""
    raise NotImplementedError
