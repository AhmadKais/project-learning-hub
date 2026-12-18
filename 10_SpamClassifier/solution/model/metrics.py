"""Precision, recall, F1 and AUC for the spam class."""
import numpy as np
import pandas as pd


def confusion(y, p, t=0.5):
    pred = p >= t
    tp = int((pred & (y == 1)).sum())
    fp = int((pred & (y == 0)).sum())
    fn = int((~pred & (y == 1)).sum())
    tn = int((~pred & (y == 0)).sum())
    return tp, fp, fn, tn


def precision_recall(y, p, t=0.5):
    tp, fp, fn, tn = confusion(y, p, t)
    precision = tp / (tp + fp) if tp + fp else 1.0
    recall = tp / (tp + fn) if tp + fn else 0.0
    return precision, recall


def f1(precision, recall):
    return 2 * precision * recall / (precision + recall) if precision + recall else 0.0


def auc(y, p):
    ranks = pd.Series(p).rank().values
    pos = y == 1
    n1, n0 = pos.sum(), (~pos).sum()
    if n1 == 0 or n0 == 0:
        return 0.5
    return float((ranks[pos].sum() - n1 * (n1 + 1) / 2) / (n1 * n0))


def report(y, p, t):
    precision, recall = precision_recall(y, p, t)
    tp, fp, fn, tn = confusion(y, p, t)
    return {"precision": precision, "recall": recall, "f1": f1(precision, recall),
            "auc": auc(y, p), "confusion": [[tn, fp], [fn, tp]],
            "fp_per_1000_ham": 1000 * fp / max(fp + tn, 1)}


def pr_curve(y, p):
    return [(t, *precision_recall(y, p, t)) for t in np.round(np.arange(0.01, 1.0, 0.01), 2)]


def roc_curve(y, p):
    out = []
    for t in np.round(np.arange(0.0, 1.01, 0.01), 2):
        tp, fp, fn, tn = confusion(y, p, t)
        out.append((fp / max(fp + tn, 1), tp / max(tp + fn, 1)))
    return out
