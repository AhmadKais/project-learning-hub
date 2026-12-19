"""The contract every model follows, and the answer for one wine."""
from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass(frozen=True)
class Prediction:
    grade: int
    confidence: float
    neighbours: tuple = ()   # (row, grade, distance) - the explanation


class Classifier(ABC):
    name = "classifier"

    @abstractmethod
    def fit(self, X, y):
        ...

    @abstractmethod
    def predict(self, X):
        ...
