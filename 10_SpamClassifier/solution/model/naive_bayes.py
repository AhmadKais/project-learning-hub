"""Multinomial Naive Bayes, written from scratch."""
import numpy as np

from model.classifier import Classifier, sigmoid


class NBClassifier(Classifier):
    name = "naive_bayes"

    def __init__(self, alpha=1.0):
        self.alpha = alpha
        self.log_prior = None
        self.log_prob = None

    def fit(self, X, y, X_val=None, y_val=None, callbacks=()):
        self.log_prior = np.log([np.mean(y == 0), np.mean(y == 1)])
        counts = np.vstack([np.asarray(X[y == c].sum(axis=0)).ravel() for c in (0, 1)])
        # in how many messages of each class a feature appears (for the vocabulary table)
        self.doc_counts = np.vstack([np.asarray((X[y == c] > 0).sum(axis=0)).ravel() for c in (0, 1)])
        counts = counts + self.alpha  # Laplace: an unseen word never gives 0
        self.log_prob = np.log(counts / counts.sum(axis=1, keepdims=True))
        return self

    def scores(self, X):
        # log space: a product of hundreds of small numbers would become 0.0
        return np.asarray(X @ self.log_prob.T) + self.log_prior

    def predict_proba(self, X):
        s = self.scores(X)
        return sigmoid(s[:, 1] - s[:, 0])

    def weights(self):
        return self.log_prob[1] - self.log_prob[0]

    def to_dict(self):
        return {"alpha": self.alpha, "log_prior": self.log_prior.tolist(),
                "log_prob": self.log_prob.tolist()}

    @staticmethod
    def from_dict(d):
        m = NBClassifier(d["alpha"])
        m.log_prior = np.array(d["log_prior"])
        m.log_prob = np.array(d["log_prob"])
        return m
