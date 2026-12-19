"""A k-d tree: split by the widest feature at the median position; prune a side that cannot be closer."""
import heapq

import numpy as np

from ml.index import NeighbourIndex
from ml.metrics import powered


class KDTreeIndex(NeighbourIndex):
    def __init__(self, leaf=16):
        self.leaf = leaf

    def make(self):
        self.root = self.split(np.arange(len(self.X)))

    def split(self, rows):
        raise NotImplementedError("stage 5")

    def query(self, v, k):
        v = np.asarray(v, dtype=float)
        heap = []       # (-distance, -row): heap[0] is the worst of the k best
        self.search(self.root, v, k, heap)
        self.queries += 1
        return sorted((-d, -r) for d, r in heap)

    def push(self, heap, k, d, row):
        raise NotImplementedError("stage 5")

    def search(self, node, v, k, heap):
        raise NotImplementedError("stage 5")
