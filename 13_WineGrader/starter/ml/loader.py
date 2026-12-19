"""Read the two UCI files, check every row, join red and white, find exact duplicates."""
import csv

import numpy as np

COLUMNS = ["fixed acidity", "volatile acidity", "citric acid", "residual sugar", "chlorides",
           "free sulfur dioxide", "total sulfur dioxide", "density", "pH", "sulphates",
           "alcohol", "quality"]


class DataError(Exception):
    pass


def to_grade(quality):
    raise NotImplementedError("stage 1")


def check_row(values, cfg):
    raise NotImplementedError("stage 1")


def read_csv(path, is_red, cfg):
    raise NotImplementedError("stage 1")


def load_both(cfg):
    red, e1 = read_csv(cfg.RED_CSV, 1, cfg)
    white, e2 = read_csv(cfg.WHITE_CSV, 0, cfg)
    rows = red + white
    X = np.array([r[0] for r in rows])
    quality = np.array([r[1] for r in rows])
    return X, quality, e1 + e2


def find_duplicates(X, quality):
    """dup_of[i] = the index of the first identical row, or -1 for the first copy."""
    raise NotImplementedError("stage 1")


def outliers(X, cfg):
    raise NotImplementedError("stage 2")
