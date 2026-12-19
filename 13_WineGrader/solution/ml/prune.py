"""Does the k-d tree pay? Count distance calculations and time, with fewer or more features."""
import time

import numpy as np

from ml.index import LinearIndex
from ml.kdtree import KDTreeIndex


def compare(Xtr, Xq, w, p, k, leaf):
    lin = LinearIndex().build(Xtr, w, p)
    tree = KDTreeIndex(leaf).build(Xtr, w, p)
    same, t_lin, t_tree = 0, [], []
    for v in Xq:
        t = time.perf_counter()
        a = lin.query(v, k)
        t_lin.append(time.perf_counter() - t)
        t = time.perf_counter()
        b = tree.query(v, k)
        t_tree.append(time.perf_counter() - t)
        same += a == b
    return {"same": same, "queries": len(Xq), "linear_calcs": lin.mean_calcs(),
            "tree_calcs": tree.mean_calcs(), "linear_ms": 1000 * float(np.median(t_lin)),
            "tree_ms": 1000 * float(np.median(t_tree))}


def curve(Xtr, Xq, order, p, k, leaf, sizes=(2, 4, 6, 8, 10, 12)):
    """Keep only the m strongest features and see how much of the data the tree must look at."""
    rows = []
    for m in sizes:
        cols = list(order[:m])
        tree = KDTreeIndex(leaf).build(Xtr[:, cols], np.ones(m), p)
        for v in Xq:
            tree.query(v[cols], k)
        rows.append({"features": m, "share": tree.mean_calcs() / len(Xtr)})
    return rows
