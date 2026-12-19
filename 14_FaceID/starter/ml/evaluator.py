"""How good is the model: accuracy, per person, known accepted and strangers rejected."""
import numpy as np


def accuracy(y, pred):
    raise NotImplementedError("stage 4")


def per_person(names, y, pred):
    """{name: accuracy} for every person in y."""
    raise NotImplementedError("stage 4")


def rejection_rates(p_known, p_strangers, t_prob):
    """(share of known photos accepted, share of stranger photos rejected)."""
    raise NotImplementedError("stage 4")
