"""Exercises - write each function, then run: pytest test_exercises.py -k ex01 -v"""
import math


def ex01_flatten(image):
    """A picture as rows of pixels -> one list, row after row.  [[1, 2], [3, 4]] -> [1, 2, 3, 4]"""
    raise NotImplementedError


def ex02_split_counts(photos_per_person, sizes):
    """How many photos of ONE person go to each part. sizes = (train, val); the rest is test."""
    raise NotImplementedError


def ex03_mean_face(photos):
    """The mean of every pixel over the photos (each photo is a list), rounded to 3 digits."""
    raise NotImplementedError


def ex04_dot(a, b):
    """sum of a[i] * b[i]."""
    raise NotImplementedError


def ex05_power_step(G, v):
    """One step of power iteration: G times v, divided by its length. Round to 4 digits."""
    raise NotImplementedError


def ex06_rayleigh(G, v):
    """lam = v . (G v) for a unit vector v, rounded to 4 digits."""
    raise NotImplementedError


def ex07_deflate(G, lam, v):
    """G - lam * v vᵀ, every number rounded to 4 digits."""
    raise NotImplementedError


def ex08_project(x, mean, face):
    """The coefficient of photo x on one eigenface: (x - mean) . face, rounded to 4 digits."""
    raise NotImplementedError


def ex09_recon_error(x, rebuilt):
    """The mean of (x - rebuilt) squared, rounded to 4 digits."""
    raise NotImplementedError


def ex10_softmax(scores):
    """exp(score - the biggest score), divided by the sum. Round to 4 digits."""
    raise NotImplementedError


def ex11_cross_entropy(probs, right):
    """-log of the probability of the right person, rounded to 4 digits."""
    raise NotImplementedError


def ex12_score_gradient(probs, right):
    """p minus one-hot: subtract 1 at the right person. Round to 4 digits."""
    raise NotImplementedError


def ex13_decide(error, probs, names, t_face, t_prob):
    """error > t_face -> "not_a_face"; the biggest probability < t_prob -> "unknown"; else the name."""
    raise NotImplementedError


def ex14_rates(p_known, p_strangers, t):
    """(share of known with p >= t, share of strangers with p < t), rounded to 3 digits."""
    raise NotImplementedError
