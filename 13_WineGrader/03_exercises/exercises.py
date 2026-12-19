"""Exercises - write each function, then run: pytest test_exercises.py -k ex01 -v"""
import heapq
import math


def ex01_grade(quality):
    """Quality 3-5 -> 'low', 6 -> 'medium', 7-9 -> 'high'."""
    raise NotImplementedError


def ex02_find_copies(rows):
    """For every row: the index of the FIRST identical row before it, or -1.  [[1,2],[3,4],[1,2]] -> [-1,-1,0]"""
    raise NotImplementedError


def ex03_zscore(column):
    """(x - mean) / std for every value (std over all values, a std of 0 becomes 1), rounded to 3 digits."""
    raise NotImplementedError


def ex04_minmax(column):
    """(x - min) / (max - min) for every value (a width of 0 becomes 1), rounded to 3 digits."""
    raise NotImplementedError


def ex05_minkowski(a, b, w, p):
    """(sum of w[i] * |a[i] - b[i]| ** p) ** (1 / p), rounded to 4 digits."""
    raise NotImplementedError


def ex06_k_nearest(wines, v, k):
    """The row numbers of the k wines nearest to v (Manhattan distance, weights 1). Equal distances: the smaller row first."""
    raise NotImplementedError


def ex07_vote(neighbours, prior, alpha):
    """neighbours = [(distance, grade)], nearest first. vote = 1 / (d + 1e-9) / prior[grade] ** alpha. Return (winner, its share rounded to 3). A tie goes to the grade of the nearest neighbour."""
    raise NotImplementedError


def ex08_f1_scores(true, pred):
    """F1 of 'low', 'medium', 'high' and their mean under 'macro', each rounded to 3 digits (0 when precision + recall is 0)."""
    raise NotImplementedError


def ex09_deal_folds(labels, folds):
    """Deal the rows of every grade to the folds like cards: the 1st row of a grade -> fold 0, the 2nd -> 1 ... Return the fold of every row."""
    raise NotImplementedError


def ex10_kd_gap(v, median, axis, w, p):
    """How close can a wine on the other side of the cut be?  w[axis] * |v[axis] - median| ** p, rounded to 4."""
    raise NotImplementedError


def ex11_keep_k_best(heap, k, dist, row):
    """heap holds (-distance, -row). Add (dist, row) if the heap has fewer than k items or the new one is closer than the worst (or as close with a smaller row). Return the k best as sorted (distance, row)."""
    raise NotImplementedError


def ex12_update_distance(D, w_old, w_new, diffs, p):
    """One weight changed from w_old to w_new: every D[i][j] + (w_new - w_old) * |diffs[i][j]| ** p, rounded to 4."""
    raise NotImplementedError


def ex13_softmax(scores):
    """exp(s - max) / the sum, rounded to 3 digits."""
    raise NotImplementedError


def ex14_class_weights(labels):
    """n / (number of grades * count of the grade) for every grade, rounded to 3.  A mistake on a rare grade costs more."""
    raise NotImplementedError
