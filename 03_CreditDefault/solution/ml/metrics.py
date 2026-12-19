"""AUC, the confusion counts at a threshold, precision, recall, and the ROC curve."""
import numpy as np


def auc(y, p):
    """The chance that a random defaulter gets a higher risk than a random payer (a tie counts half).
    With ranks (Mann-Whitney): sort by p; equal p values share their average rank."""
    y, p = np.asarray(y), np.asarray(p, dtype=float)
    n_pos, n_neg = int(np.sum(y == 1)), int(np.sum(y == 0))
    if n_pos == 0 or n_neg == 0:
        return 0.5
    order = np.argsort(p, kind="mergesort")
    sorted_p = p[order]
    ranks = np.empty(len(p))
    i = 0
    while i < len(p):
        j = i
        while j + 1 < len(p) and sorted_p[j + 1] == sorted_p[i]:
            j += 1
        ranks[order[i:j + 1]] = (i + j) / 2 + 1
        i = j + 1
    return float((ranks[y == 1].sum() - n_pos * (n_pos + 1) / 2) / (n_pos * n_neg))


def confusion(y, p, t):
    """(tp, fp, fn, tn) when every customer with p >= t is called."""
    y, called = np.asarray(y), np.asarray(p) >= t
    return (int(np.sum(called & (y == 1))), int(np.sum(called & (y == 0))),
            int(np.sum(~called & (y == 1))), int(np.sum(~called & (y == 0))))


def precision_recall(y, p, t):
    tp, fp, fn, _ = confusion(y, p, t)
    return (tp / (tp + fp) if tp + fp else 0.0), (tp / (tp + fn) if tp + fn else 0.0)


def report(y, p, t):
    tp, fp, fn, tn = confusion(y, p, t)
    precision, recall = precision_recall(y, p, t)
    return {"auc": auc(y, p), "accuracy": (tp + tn) / len(y), "precision": precision, "recall": recall,
            "called": tp + fp, "n": len(y)}


def roc_curve(y, p):
    """(false positive rate, true positive rate) for every threshold, from high to low."""
    y = np.asarray(y)
    order = np.argsort(-np.asarray(p), kind="mergesort")
    tps = np.cumsum(y[order] == 1)
    fps = np.cumsum(y[order] == 0)
    return np.r_[0, fps / max(fps[-1], 1)], np.r_[0, tps / max(tps[-1], 1)]
