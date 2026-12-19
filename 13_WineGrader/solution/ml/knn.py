"""k nearest neighbours: closer wines vote louder, rare grades are lifted by alpha."""
import numpy as np

from ml.classifier import Classifier, Prediction
from ml.index import make_index


def vote(dists, labels, prior, alpha, classes=3):
    score = np.zeros(classes)
    for d, label in zip(dists, labels):
        score[label] += 1.0 / (d + 1e-9) / prior[label] ** alpha
    tied = np.flatnonzero(score == score.max())
    best = labels[0] if labels[0] in tied else tied[0]   # a tie goes to the nearest wine
    return int(best), float(score[best] / score.sum())


class KNNClassifier(Classifier):
    name = "knn"

    def __init__(self, k=15, p=1, alpha=0.5, weights=None, index="linear", leaf=16):
        self.k, self.p, self.alpha = k, p, alpha
        self.weights = weights
        self.index_name, self.leaf = index, leaf

    def fit(self, X, y):
        self.y = np.asarray(y)
        self.prior = np.bincount(self.y, minlength=3) / len(self.y)
        w = np.ones(X.shape[1]) if self.weights is None else np.asarray(self.weights, dtype=float)
        self.index = make_index(self.index_name, self.leaf).build(X, w, self.p)
        return self

    def explain(self, v):
        pairs = self.index.query(v, self.k)
        dists = [d ** (1 / self.p) for d, _ in pairs]
        labels = [int(self.y[r]) for _, r in pairs]
        grade, confidence = vote(dists, labels, self.prior, self.alpha)
        neighbours = tuple((r, label, d) for (_, r), label, d in zip(pairs, labels, dists))
        return Prediction(grade, confidence, neighbours)

    def predict(self, X):
        return np.array([self.explain(v).grade for v in X])
