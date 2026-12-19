"""Learn one weight per feature by coordinate search: try w[i] * 0 / 0.5 / 1.5 / 2, keep what helps."""
import numpy as np

from ml.callbacks import EarlyStopping
from ml.fold_distances import FoldDistances, mean_score
from ml.folds import stratified_kfold


def inner_folds(X, y, w, p, cfg, seed):
    return [FoldDistances(X[tr], y[tr], X[va], y[va], w, p, max(cfg.KS))
            for tr, va in stratified_kfold(y, cfg.INNER_FOLDS, seed)]


def learn_weights(X, y, k, p, alpha, cfg, callbacks=(), seed=0):
    w = np.ones(X.shape[1])
    fds = inner_folds(X, y, w, p, cfg, seed)
    best = mean_score(fds, k, alpha)[0]
    stopper = EarlyStopping("score", "max", patience=1, min_delta=cfg.MIN_GAIN)
    callbacks = [stopper, *callbacks]
    for cb in callbacks:
        cb.on_end(0, {"score": best, "weights": w.tolist(), "state": w.copy()})
    for rnd in range(1, cfg.MAX_ROUNDS + 1):
        for i in range(len(w)):
            for factor in cfg.FACTORS:
                new = w[i] * factor
                if new == w[i]:
                    continue
                Ds = [f.changed(i, new) for f in fds]
                score = mean_score(fds, k, alpha, [f.nearest(D) for f, D in zip(fds, Ds)])[0]
                if score > best + cfg.MIN_GAIN:
                    best = score
                    for f, D in zip(fds, Ds):
                        f.commit(i, new, D)
                    w[i] = new
        for cb in callbacks:
            cb.on_end(rnd, {"score": best, "weights": w.tolist(), "state": w.copy()})
        if any(cb.stop for cb in callbacks):
            break
    return w, best
