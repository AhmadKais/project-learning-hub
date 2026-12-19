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
        self.centres = np.array([X[y == c].mean(axis=0) for c in range(3)])
        return self

    def predict(self, X):
        d = ((X[:, None, :] - self.centres[None, :, :]) ** 2).sum(axis=2)
        return d.argmin(axis=1)
