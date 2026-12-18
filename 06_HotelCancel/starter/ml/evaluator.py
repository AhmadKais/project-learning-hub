"""AUC, F1 and the money cost of a threshold."""
import numpy as np
import pandas as pd


def auc(y, p):
    # chance that a random cancelled booking gets a higher score than a kept one
    raise NotImplementedError("stage 3")


def confusion(y, p, t=0.5):
    raise NotImplementedError("stage 3")


def metrics(y, p, t=0.5):
    raise NotImplementedError("stage 3")


def cost(y, p, t, room_price=100, compensation=300):
    # missed cancellation = empty room, false alarm = guest without a room
    raise NotImplementedError("stage 5")


def best_threshold(y, p, room_price=100, compensation=300):
    raise NotImplementedError("stage 5")
