"""What every classifier can do (Strategy)."""
from abc import ABC, abstractmethod


class Classifier(ABC):
    @abstractmethod
    def fit(self, Z, y):
        ...

    @abstractmethod
    def predict_proba(self, Z):
        ...

    def predict(self, Z):
        return self.predict_proba(Z).argmax(axis=1)
