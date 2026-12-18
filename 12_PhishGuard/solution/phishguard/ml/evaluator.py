"""Precision, recall, F1, the confusion matrix, AUC and the threshold rule."""
import numpy as np
import pandas as pd

THRESHOLDS = np.round(np.arange(0.0, 1.001, 0.01), 2)


def confusion(y, p, t):
    pred = p >= t
    return {"tp": int((pred & (y == 1)).sum()), "fp": int((pred & (y == 0)).sum()),
            "fn": int((~pred & (y == 1)).sum()), "tn": int((~pred & (y == 0)).sum())}


def metrics(y, p, t=0.5):
    c = confusion(y, p, t)
    precision = c["tp"] / (c["tp"] + c["fp"]) if c["tp"] + c["fp"] else 1.0
    recall = c["tp"] / (c["tp"] + c["fn"]) if c["tp"] + c["fn"] else 0.0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    return dict(c, precision=precision, recall=recall, f1=f1, accuracy=(c["tp"] + c["tn"]) / len(y))


def auc(y, p):
    ranks = pd.Series(p).rank().values
    n1, n0 = int((y == 1).sum()), int((y == 0).sum())
    if n1 == 0 or n0 == 0:
        return 0.5
    return float((ranks[y == 1].sum() - n1 * (n1 + 1) / 2) / (n1 * n0))


def pr_curve(y, p):
    return [(float(t), metrics(y, p, t)["precision"], metrics(y, p, t)["recall"]) for t in THRESHOLDS]


def choose_threshold(y, p, floor=0.90):
    """The LOWEST t whose precision on validation is at least the floor (stated policy)."""
    for t in THRESHOLDS:
        if metrics(y, p, t)["precision"] >= floor:
            return float(t)
    return 1.0
