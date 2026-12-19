"""How good is the model: accuracy, per person, known accepted and strangers rejected."""
import numpy as np


def accuracy(y, pred):
    return float((np.asarray(y) == np.asarray(pred)).mean())


def per_person(names, y, pred):
    """{name: accuracy} for every person in y."""
    y, pred = np.asarray(y), np.asarray(pred)
    return {names[c]: accuracy(y[y == c], pred[y == c]) for c in sorted(set(y))}


def rejection_rates(p_known, p_strangers, t_prob):
    """(share of known photos accepted, share of stranger photos rejected)."""
    accepted = float((np.asarray(p_known) >= t_prob).mean())
    rejected = float((np.asarray(p_strangers) < t_prob).mean())
    return accepted, rejected
