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
        if len(rows) <= self.leaf:
            return ("leaf", rows)
        part = self.X[rows]
        spread = (part.max(axis=0) - part.min(axis=0)) * self.w
        axis = int(np.argmax(spread))
        if spread[axis] == 0:
            return ("leaf", rows)    # all the points are the same here
        order = rows[np.argsort(part[:, axis], kind="stable")]
        mid = len(order) // 2
        median = self.X[order[mid], axis]
        return ("node", axis, median, self.split(order[:mid]), self.split(order[mid:]))

    def query(self, v, k):
        v = np.asarray(v, dtype=float)
        heap = []       # (-distance, -row): heap[0] is the worst of the k best
        self.search(self.root, v, k, heap)
        self.queries += 1
        return sorted((-d, -r) for d, r in heap)

    def push(self, heap, k, d, row):
        item = (-d, -row)
        if len(heap) < k:
            heapq.heappush(heap, item)
        elif item > heap[0]:            # closer than the worst, or as close with a smaller row
            heapq.heapreplace(heap, item)

    def search(self, node, v, k, heap):
        if node[0] == "leaf":
            rows = node[1]
            d = powered(v, self.X[rows], self.w, self.p)
            self.calcs += len(rows)
            for dist, row in zip(d, rows):
                self.push(heap, k, float(dist), int(row))
            return
        _, axis, median, left, right = node
        near, far = (left, right) if v[axis] < median else (right, left)
        self.search(near, v, k, heap)
        gap = self.w[axis] * abs(v[axis] - median) ** self.p
        if len(heap) < k or gap <= -heap[0][0]:
            self.search(far, v, k, heap)
