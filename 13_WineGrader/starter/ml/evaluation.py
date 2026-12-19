"""Nested cross-validation: the outer test fold is never seen by scaling, tuning or weight learning."""
import time

import numpy as np

from ml.baselines import CentroidClassifier, MajorityClassifier
from ml.folds import stratified_holdout, stratified_kfold
from ml.knn import KNNClassifier
from ml.mlp import NeuralNetClassifier
from ml.scaler import make_scaler
from ml.scores import macro_f1, summary
from ml.softmax import SoftmaxClassifier
from ml.tuning import tune_knn
from ml.weights import learn_weights

MODELS = ["majority", "centroid", "knn-unscaled", "knn-uniform", "knn-weighted", "softmax", "mlp"]


def best_net(A, y, cfg, seed):
    """The network grid, chosen on a validation part of the training fold."""
    tr, va = stratified_holdout(y, cfg.VAL_PART, seed)
    best, best_f1 = None, -1
    for hidden in cfg.HIDDEN:
        for lr in cfg.NET_LRS:
            for dropout in cfg.DROPOUTS:
                net = NeuralNetClassifier(cfg, hidden, lr, dropout, seed)
                net.fit(A[tr], y[tr], A[va], y[va])
                f1 = macro_f1(y[va], net.predict(A[va]))
                if f1 > best_f1:
                    best, best_f1 = net, f1
    return best


def run_fold(X, y, tr, te, cfg, seed):
    raise NotImplementedError("stage 6b")


def nested_cv(X, y, cfg, on_fold=None):
    results = {m: [] for m in MODELS}
    folds = []
    for f, (tr, te) in enumerate(stratified_kfold(y, cfg.OUTER_FOLDS, cfg.SEED)):
        out, extra = run_fold(X, y, tr, te, cfg, cfg.SEED + f)
        for name, (pred, ms) in out.items():
            results[name].append({**summary(y[te], pred), "ms": ms, "pred": pred})
        folds.append({"fold": f, "test": te, **extra})
        if on_fold:
            on_fold(f, results, folds[-1])
    return results, folds


def mean_std(results, key):
    v = np.array([r[key] for r in results])
    return float(v.mean()), float(v.std())


def optimistic(X, y, cfg):
    """Not nested: the settings are chosen on the same folds that report the score - too good."""
    best, _ = tune_knn(X, y, cfg, cfg.SEED)
    return best["macro_f1"]
