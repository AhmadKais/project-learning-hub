"""All the distances of one validation fold, kept in a matrix.
Changing one weight changes only one term of every distance: D_new = D + (w_new - w_old) * |a_i - b_i| ** p."""
import numpy as np

from ml.metrics import powered_matrix
from ml.scores import macro_f1, per_class, confusion


class FoldDistances:
    def __init__(self, Xtr, ytr, Xva, yva, w, p, kmax=31):
        self.Xtr, self.ytr, self.Xva, self.yva = Xtr, ytr, Xva, yva
        self.w = np.array(w, dtype=float)
        self.p = p
        self.kmax = min(kmax, len(Xtr))
        self.prior = np.bincount(ytr, minlength=3) / len(ytr)
        self.D = powered_matrix(Xva, Xtr, self.w, p)

    def column(self, i):
        return np.abs(self.Xva[:, i, None] - self.Xtr[None, :, i]) ** self.p

    def changed(self, i, new_w):
        return self.D + (new_w - self.w[i]) * self.column(i)

    def commit(self, i, new_w, D):
        self.w[i] = new_w
        self.D = D

    def nearest(self, D=None):
        """The kmax nearest training wines of every validation wine, nearest first."""
        D = self.D if D is None else D
        part = np.argpartition(D, self.kmax - 1, axis=1)[:, :self.kmax]
        d = np.take_along_axis(D, part, axis=1)
        order = np.lexsort((part, d), axis=1)
        return np.take_along_axis(part, order, axis=1), np.take_along_axis(d, order, axis=1)

    def predict(self, k, alpha, near=None):
        rows, d = self.nearest() if near is None else near
        rows, d = rows[:, :k], d[:, :k] ** (1 / self.p)
        labels = self.ytr[rows]
        votes = 1.0 / (d + 1e-9) / self.prior[labels] ** alpha
        score = np.zeros((len(rows), 3))
        for c in range(3):
            score[:, c] = (votes * (labels == c)).sum(axis=1)
        nearest = labels[:, 0]
        tied = score == score.max(axis=1, keepdims=True)
        return np.where(tied[np.arange(len(rows)), nearest], nearest, score.argmax(axis=1))

    def score(self, k, alpha, near=None):
        pred = self.predict(k, alpha, near)
        return macro_f1(self.yva, pred), float(per_class(confusion(self.yva, pred))[1][2])


def mean_score(fds, k, alpha, nears=None):
    nears = nears or [None] * len(fds)
    s = np.array([f.score(k, alpha, n) for f, n in zip(fds, nears)])
    return float(s[:, 0].mean()), float(s[:, 1].mean())
