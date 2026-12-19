"""How good are the probabilities? Log loss (the main score), Brier, accuracy and calibration."""
import numpy as np


def log_loss(p, y):
    raise NotImplementedError("stage 4")


def brier(p, y):
    raise NotImplementedError("stage 4")


def accuracy(p, y):
    return float(np.mean(p.argmax(axis=1) == y))


def calibration(p_home, home_won, bins=10):
    """Cut the predictions into bins by p(home). In a calibrated model, predicted = actual."""
    raise NotImplementedError("stage 4")


def report(p, y):
    return {"log_loss": log_loss(p, y), "brier": brier(p, y), "accuracy": accuracy(p, y), "n": int(len(y))}


def by_group(p, y, groups):
    """The same scores for every group (a continent, friendly / tournament ...)."""
    raise NotImplementedError("stage 4")
