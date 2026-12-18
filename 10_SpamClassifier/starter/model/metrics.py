"""Precision, recall, F1 and AUC for the spam class."""
import numpy as np
import pandas as pd


def confusion(y, p, t=0.5):
    raise NotImplementedError("stage 5")


def precision_recall(y, p, t=0.5):
    raise NotImplementedError("stage 5")


def f1(precision, recall):
    return 2 * precision * recall / (precision + recall) if precision + recall else 0.0


def auc(y, p):
    raise NotImplementedError("stage 5")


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
