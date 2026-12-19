"""How good are the probabilities? Log loss (the main score), Brier, accuracy and calibration."""
import numpy as np


def log_loss(p, y):
    return float(-np.mean(np.log(p[np.arange(len(y)), y] + 1e-12)))


def brier(p, y):
    onehot = np.eye(3)[y]
    return float(np.mean(((p - onehot) ** 2).sum(axis=1)))


def accuracy(p, y):
    return float(np.mean(p.argmax(axis=1) == y))


def calibration(p_home, home_won, bins=10):
    """Cut the predictions into bins by p(home). In a calibrated model, predicted = actual."""
    p_home, home_won = np.asarray(p_home), np.asarray(home_won, dtype=float)
    rows = []
    for i in range(bins):
        low, high = i / bins, (i + 1) / bins
        inside = (p_home >= low) & ((p_home < high) | (i == bins - 1))
        if inside.any():
            rows.append({"bin": f"{low:.1f}-{high:.1f}", "n": int(inside.sum()),
                         "predicted": float(p_home[inside].mean()), "actual": float(home_won[inside].mean())})
    return rows


def report(p, y):
    return {"log_loss": log_loss(p, y), "brier": brier(p, y), "accuracy": accuracy(p, y), "n": int(len(y))}


def by_group(p, y, groups):
    """The same scores for every group (a continent, friendly / tournament ...)."""
    groups = np.asarray(groups)
    return {g: report(p[groups == g], y[groups == g]) for g in sorted(set(groups))}
