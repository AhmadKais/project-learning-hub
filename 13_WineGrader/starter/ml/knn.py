"""k nearest neighbours: closer wines vote louder, rare grades are lifted by alpha."""
import numpy as np

from ml.classifier import Classifier, Prediction
from ml.index import make_index


def vote(dists, labels, prior, alpha, classes=3):
    raise NotImplementedError("stage 4")


class KNNClassifier(Classifier):
    name = "knn"

    def __init__(self, k=15, p=1, alpha=0.5, weights=None, index="linear", leaf=16):
        self.k, self.p, self.alpha = k, p, alpha
        self.weights = weights
        self.index_name, self.leaf = index, leaf

    def fit(self, X, y):
        raise NotImplementedError("stage 4")

    def explain(self, v):
        raise NotImplementedError("stage 4")

    def predict(self, X):
        return np.array([self.explain(v).grade for v in X])
