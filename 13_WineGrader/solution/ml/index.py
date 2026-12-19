"""Neighbour search. Every index answers query(v, k) with (powered distance, row) pairs, nearest first;
equal distances are ordered by row, so two indexes can be compared exactly."""
from abc import ABC, abstractmethod

import numpy as np

from ml.metrics import powered


class NeighbourIndex(ABC):
    def build(self, X, w, p):
        self.X = np.asarray(X, dtype=float)
        self.w = np.asarray(w, dtype=float)
        self.p = p
        self.calcs = 0      # how many distances were computed
        self.queries = 0
        self.make()
        return self

    def make(self):
        pass

    @abstractmethod
    def query(self, v, k):
        ...

    def mean_calcs(self):
        return self.calcs / max(self.queries, 1)


class LinearIndex(NeighbourIndex):
    def query(self, v, k):
        d = powered(np.asarray(v, dtype=float), self.X, self.w, self.p)
        self.calcs += len(d)
        self.queries += 1
        order = np.argsort(d, kind="stable")[:k]
        return [(float(d[i]), int(i)) for i in order]


def make_index(name, leaf=16):
    if name == "kdtree":
        from ml.kdtree import KDTreeIndex
        return KDTreeIndex(leaf)
    return LinearIndex()
