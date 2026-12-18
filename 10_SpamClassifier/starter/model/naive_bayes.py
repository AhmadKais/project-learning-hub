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
        raise NotImplementedError("stage 4")

    def scores(self, X):
        # log space: a product of hundreds of small numbers would become 0.0
        raise NotImplementedError("stage 4")

    def predict_proba(self, X):
        raise NotImplementedError("stage 4")

    def weights(self):
        raise NotImplementedError("stage 4")

    def to_dict(self):
        return {"alpha": self.alpha, "log_prior": self.log_prior.tolist(),
                "log_prob": self.log_prob.tolist()}

    @staticmethod
    def from_dict(d):
        m = NBClassifier(d["alpha"])
        m.log_prior = np.array(d["log_prior"])
        m.log_prob = np.array(d["log_prob"])
        return m
