"""The baseline: the label of the closest training photo (1-NN)."""
import numpy as np

from ml.classifier import Classifier


class NearestNeighbour(Classifier):
    def __init__(self, n_classes):
        self.n_classes = n_classes

    def fit(self, Z, y):
        self.Z = Z
        self.y = y
        return self

    def distances(self, Z):
        return ((Z[:, None, :] - self.Z[None, :, :]) ** 2).sum(axis=2)

    def predict_proba(self, Z):
        raise NotImplementedError("stage 3")
