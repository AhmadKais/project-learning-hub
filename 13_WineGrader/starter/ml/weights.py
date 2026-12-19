"""Learn one weight per feature by coordinate search: try w[i] * 0 / 0.5 / 1.5 / 2, keep what helps."""
import numpy as np

from ml.callbacks import EarlyStopping
from ml.fold_distances import FoldDistances, mean_score
from ml.folds import stratified_kfold


def inner_folds(X, y, w, p, cfg, seed):
    return [FoldDistances(X[tr], y[tr], X[va], y[va], w, p, max(cfg.KS))
            for tr, va in stratified_kfold(y, cfg.INNER_FOLDS, seed)]


def learn_weights(X, y, k, p, alpha, cfg, callbacks=(), seed=0):
    raise NotImplementedError("stage 6")
