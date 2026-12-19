"""Does the k-d tree pay? Count distance calculations and time, with fewer or more features."""
import time

import numpy as np

from ml.index import LinearIndex
from ml.kdtree import KDTreeIndex


def compare(Xtr, Xq, w, p, k, leaf):
    raise NotImplementedError("stage 8")


def curve(Xtr, Xq, order, p, k, leaf, sizes=(2, 4, 6, 8, 10, 12)):
    """Keep only the m strongest features and see how much of the data the tree must look at."""
    raise NotImplementedError("stage 8")
