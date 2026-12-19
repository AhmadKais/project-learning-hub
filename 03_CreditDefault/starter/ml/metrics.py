"""AUC, the confusion counts at a threshold, precision, recall, and the ROC curve."""
import numpy as np


def auc(y, p):
    """The chance that a random defaulter gets a higher risk than a random payer (a tie counts half).
    With ranks (Mann-Whitney): sort by p; equal p values share their average rank."""
    raise NotImplementedError("stage 3")


def confusion(y, p, t):
    """(tp, fp, fn, tn) when every customer with p >= t is called."""
    raise NotImplementedError("stage 4")


def precision_recall(y, p, t):
    raise NotImplementedError("stage 4")


def report(y, p, t):
    tp, fp, fn, tn = confusion(y, p, t)
    precision, recall = precision_recall(y, p, t)
    return {"auc": auc(y, p), "accuracy": (tp + tn) / len(y), "precision": precision, "recall": recall,
            "called": tp + fp, "n": len(y)}


def roc_curve(y, p):
    """(false positive rate, true positive rate) for every threshold, from high to low."""
    raise NotImplementedError("stage 4")
