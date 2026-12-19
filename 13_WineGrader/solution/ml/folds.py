"""Stratified folds: every fold keeps the share of low / medium / high of the whole data."""
import numpy as np


def stratified_kfold(y, folds, seed):
    rng = np.random.default_rng(seed)
    fold_of = np.zeros(len(y), dtype=int)
    for c in np.unique(y):
        rows = rng.permutation(np.flatnonzero(y == c))
        fold_of[rows] = np.arange(len(rows)) % folds   # deal the cards one by one
    return [(np.flatnonzero(fold_of != f), np.flatnonzero(fold_of == f)) for f in range(folds)]


def stratified_holdout(y, part, seed):
    rng = np.random.default_rng(seed)
    val = []
    for c in np.unique(y):
        rows = rng.permutation(np.flatnonzero(y == c))
        val.extend(rows[:round(len(rows) * part)])
    val = np.sort(np.array(val))
    return np.setdiff1d(np.arange(len(y)), val), val
