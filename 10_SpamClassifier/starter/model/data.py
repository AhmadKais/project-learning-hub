"""Load the messages, remove duplicates, and split 70/15/15 by class."""
import numpy as np


def load_messages(path):
    raise NotImplementedError("stage 1")


def stratified_split(y, seed=42, parts=(0.70, 0.15)):
    """Every part keeps the same share of spam."""
    raise NotImplementedError("stage 1")


def overlap(texts, a, b):
    """How many texts are in both parts - must be 0."""
    raise NotImplementedError("stage 1")
