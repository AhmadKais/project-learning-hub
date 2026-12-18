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
        df = Counter()
        for m in messages:
            df.update(set(self.tokenizer.tokens(m.text, self.ngram)))
        best = sorted(df.items(), key=lambda t: (-t[1], t[0]))[:self.vocab_size]
        self.vocab = {w: i for i, (w, _) in enumerate(best)}
        n = len(messages)
        self.idf = np.array([math.log(n / (1 + c)) + 1 for _, c in best])
        hand = np.array([hand_vector(m) for m in messages])
        self.hand_max = hand.max(axis=0)
        self.hand_max[self.hand_max == 0] = 1.0
        return self

    def tfidf_row(self, msg):
        tokens = self.tokenizer.tokens(msg.text, self.ngram)
        counts = Counter(t for t in tokens if t in self.vocab)
        cols = [self.vocab[t] for t in counts]
        vals = np.array([counts[t] / len(tokens) * self.idf[self.vocab[t]] for t in counts])
        norm = np.sqrt((vals ** 2).sum())
        return cols, (vals / norm if norm > 0 else vals)

    def transform(self, messages):
        rows, cols, vals = [], [], []
        d = len(self.vocab)
        for i, m in enumerate(messages):
            c, v = self.tfidf_row(m)
            hand = np.clip(np.array(hand_vector(m)) / self.hand_max, 0, 1)
            rows += [i] * (len(c) + len(hand))
            cols += c + list(range(d, d + len(hand)))
            vals += list(v) + list(hand)
        return sp.csr_matrix((vals, (rows, cols)), shape=(len(messages), d + len(HAND_NAMES)))

    def feature_names(self):
        return list(self.vocab) + HAND_NAMES

    def to_dict(self):
        return {"vocab": list(self.vocab), "idf": self.idf.tolist(),
                "hand_max": self.hand_max.tolist(), "ngram": self.ngram}

    @staticmethod
    def from_dict(d, tokenizer):
        fe = FeatureEngineer(tokenizer, len(d["vocab"]), d["ngram"])
        fe.vocab = {w: i for i, w in enumerate(d["vocab"])}
        fe.idf = np.array(d["idf"])
        fe.hand_max = np.array(d["hand_max"])
        return fe
