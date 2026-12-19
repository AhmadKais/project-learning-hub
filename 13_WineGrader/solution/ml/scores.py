"""Accuracy, the confusion matrix, precision / recall / F1 per class and macro-F1."""
import numpy as np


def confusion(y_true, y_pred, classes=3):
    cm = np.zeros((classes, classes), dtype=int)
    np.add.at(cm, (y_true, y_pred), 1)
    return cm  # rows: the true grade, columns: the predicted grade


def per_class(cm):
    tp = np.diag(cm).astype(float)
    precision = tp / np.maximum(cm.sum(axis=0), 1)
    recall = tp / np.maximum(cm.sum(axis=1), 1)
    f1 = np.where(precision + recall > 0, 2 * precision * recall / np.maximum(precision + recall, 1e-12), 0)
    return precision, recall, f1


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
