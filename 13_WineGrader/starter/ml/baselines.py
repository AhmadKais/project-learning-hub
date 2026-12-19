"""Two models to beat: always the most common grade, and the nearest class centre."""
import numpy as np

from ml.classifier import Classifier


class MajorityClassifier(Classifier):
    name = "majority"

    def fit(self, X, y):
        self.grade = int(np.bincount(y).argmax())
        return self

    def predict(self, X):
        return np.full(len(X), self.grade)


class CentroidClassifier(Classifier):
    name = "centroid"

    def fit(self, X, y):
        raise NotImplementedError("stage 4")

    def predict(self, X):
        raise NotImplementedError("stage 4")
