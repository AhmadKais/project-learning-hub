"""Precision, recall, F1, the confusion matrix, AUC and the threshold rule."""
import numpy as np
import pandas as pd

THRESHOLDS = np.round(np.arange(0.0, 1.001, 0.01), 2)


def confusion(y, p, t):
    raise NotImplementedError("stage 5")


def metrics(y, p, t=0.5):
    raise NotImplementedError("stage 5")


def auc(y, p):
    raise NotImplementedError("stage 5")


def pr_curve(y, p):
    return [(float(t), metrics(y, p, t)["precision"], metrics(y, p, t)["recall"]) for t in THRESHOLDS]


def choose_threshold(y, p, floor=0.90):
    """The LOWEST t whose precision on validation is at least the floor (stated policy)."""
    raise NotImplementedError("stage 6")
