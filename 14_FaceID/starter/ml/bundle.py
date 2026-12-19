"""The model package: npy / npz / json files with a sha256 of each. Never pickle."""
import hashlib
import json
from pathlib import Path

import numpy as np

from ml.pca import PCA
from ml.reject import RejectRule
from ml.softmax import SoftmaxClassifier

FILES = ["mean.npy", "faces.npy", "W.npz", "thresholds.json"]


class BundleError(Exception):
    pass


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


class Bundle:
    def __init__(self, pca, model, rule, names, meta):
        self.pca = pca
        self.model = model
        self.rule = rule
        self.names = names
        self.meta = meta

    def save(self, folder):
        raise NotImplementedError("stage 6a")

    @staticmethod
    def load(folder):
        raise NotImplementedError("stage 6a")
