"""AUC, F1 and the money cost of a threshold."""
import numpy as np
import pandas as pd


def auc(y, p):
    # chance that a random cancelled booking gets a higher score than a kept one
    ranks = pd.Series(p).rank().values
    pos = y == 1
    n1, n0 = pos.sum(), (~pos).sum()
    if n1 == 0 or n0 == 0:
        return 0.5
    return float((ranks[pos].sum() - n1 * (n1 + 1) / 2) / (n1 * n0))


def confusion(y, p, t=0.5):
    pred = p >= t
    tp = int((pred & (y == 1)).sum())
    fp = int((pred & (y == 0)).sum())
    fn = int((~pred & (y == 1)).sum())
    tn = int((~pred & (y == 0)).sum())
    return tp, fp, fn, tn


def metrics(y, p, t=0.5):
    tp, fp, fn, tn = confusion(y, p, t)
    precision = tp / (tp + fp) if tp + fp else 0.0
    recall = tp / (tp + fn) if tp + fn else 0.0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    return {"acc": (tp + tn) / len(y), "precision": precision, "recall": recall,
            "f1": f1, "auc": auc(y, p)}


def cost(y, p, t, room_price=100, compensation=300):
    # missed cancellation = empty room, false alarm = guest without a room
    tp, fp, fn, tn = confusion(y, p, t)
    return fn * room_price + fp * compensation


def best_threshold(y, p, room_price=100, compensation=300):
    table = []
    for t in np.round(np.arange(0.01, 1.0, 0.01), 2):
        table.append((float(t), cost(y, p, t, room_price, compensation)))
    best = min(table, key=lambda r: r[1])
    return best[0], table
