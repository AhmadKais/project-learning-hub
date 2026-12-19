"""Three ways to turn a rating gap d into (home, draw, away) - the same interface for all (Strategy)."""
from abc import ABC, abstractmethod

import numpy as np

from ml.callbacks import EarlyStopping
from ml.elo import expected
from ml.softmax import SoftmaxGD, features


class OutcomeModel(ABC):
    name = "model"

    def fit(self, d, y, dv=None, yv=None):
        return self

    @abstractmethod
    def predict_proba(self, d):
        ...


class FrequencyModel(OutcomeModel):
    """Always the shares of the training years - it knows nothing about the teams."""
    name = "frequencies"

    def fit(self, d, y, dv=None, yv=None):
        self.shares = np.bincount(y, minlength=3) / len(y)
        return self

    def predict_proba(self, d):
        return np.tile(self.shares, (len(d), 1))


class EloDrawModel(OutcomeModel):
    """Elo for home against away, and a fixed share of draws."""
    name = "elo + fixed draw"

    def fit(self, d, y, dv=None, yv=None):
        self.draw = float(np.mean(y == 1))
        return self

    def predict_proba(self, d):
        e = np.array([expected(x) for x in d])
        return np.column_stack([e * (1 - self.draw), np.full(len(e), self.draw), (1 - e) * (1 - self.draw)])


class EloSoftmaxModel(OutcomeModel):
    """Elo gap -> softmax, trained with gradient descent and early stopping."""
    name = "elo + softmax"

    def __init__(self, lr=1.0, epochs=3000, patience=50, callbacks=()):
        self.net = SoftmaxGD(lr=lr)
        self.epochs, self.patience = epochs, patience
        self.callbacks = list(callbacks)

    def fit(self, d, y, dv=None, yv=None):
        self.stopper = EarlyStopping(self.patience)
        self.net.fit(features(d), y, features(dv), yv, self.epochs, [self.stopper, *self.callbacks])
        return self

    def predict_proba(self, d):
        return self.net.forward(features(d))
