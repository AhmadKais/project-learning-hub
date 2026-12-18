"""TF-IDF on words and word pairs, plus the seven hand features."""
import math
from collections import Counter

import numpy as np
import scipy.sparse as sp

from model.hand_features import HAND_NAMES, hand_vector


class FeatureEngineer:
    def __init__(self, tokenizer, vocab_size=5000, ngram=2):
        self.tokenizer = tokenizer
        self.vocab_size = vocab_size
        self.ngram = ngram
        self.vocab = {}
        self.idf = None
        self.hand_max = None

    def fit(self, messages):
        """Learn the vocabulary, the IDF and the hand-feature scale from TRAIN messages."""
        raise NotImplementedError("stage 3")

    def tfidf_row(self, msg):
        raise NotImplementedError("stage 3")

    def transform(self, messages):
        raise NotImplementedError("stage 3")

    def feature_names(self):
        return list(self.vocab) + HAND_NAMES

    def to_dict(self):
        return {"vocab": list(self.vocab), "idf": self.idf.tolist(),
                "hand_max": self.hand_max.tolist(), "ngram": self.ngram}

    @staticmethod
    def from_dict(d, tokenizer):
        raise NotImplementedError("stage 3")
