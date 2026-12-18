"""Both models have the same face (Strategy): fit, predict_proba, weights."""
from abc import ABC, abstractmethod

import numpy as np


def sigmoid(z):
    return 1.0 / (1.0 + np.exp(-np.clip(z, -30, 30)))


class Classifier(ABC):
    name = ""

    @abstractmethod
    def fit(self, X, y, X_val=None, y_val=None, callbacks=()):
        """Learn from the training matrix."""

    @abstractmethod
    def predict_proba(self, X):
        """P(spam) for every row."""

    @abstractmethod
    def weights(self):
        """One number per feature: positive = spam, negative = ham."""

    @abstractmethod
    def to_dict(self):
        """Everything needed to rebuild the model, for JSON."""
