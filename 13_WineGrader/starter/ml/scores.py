"""Accuracy, the confusion matrix, precision / recall / F1 per class and macro-F1."""
import numpy as np


def confusion(y_true, y_pred, classes=3):
    raise NotImplementedError("stage 4")


def per_class(cm):
    raise NotImplementedError("stage 4")


def macro_f1(y_true, y_pred):
    return float(per_class(confusion(y_true, y_pred))[2].mean())


def accuracy(y_true, y_pred):
    return float(np.mean(y_true == y_pred))


def summary(y_true, y_pred):
    cm = confusion(y_true, y_pred)
    precision, recall, f1 = per_class(cm)
    return {"accuracy": accuracy(y_true, y_pred), "macro_f1": float(f1.mean()),
            "recall_high": float(recall[2]), "precision": precision.tolist(),
            "recall": recall.tolist(), "f1": f1.tolist(), "confusion": cm.tolist()}
