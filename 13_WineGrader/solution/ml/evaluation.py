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
    params, table = tune_knn(X[tr], y[tr], cfg, seed)
    k, p, alpha = params["k"], params["p"], params["alpha"]
    s = make_scaler(params["scaling"]).fit(X[tr])      # fitted on the training fold only
    A, B = s.transform(X[tr]), s.transform(X[te])
    w, _ = learn_weights(A, y[tr], k, p, alpha, cfg, seed=seed)
    z = make_scaler("zscore").fit(X[tr])
    Az, Bz = z.transform(X[tr]), z.transform(X[te])
    models = {"majority": (MajorityClassifier(), X[tr], X[te]),
              "centroid": (CentroidClassifier(), Az, Bz),
              "knn-unscaled": (KNNClassifier(k, p, alpha), X[tr], X[te]),
              "knn-uniform": (KNNClassifier(k, p, alpha), A, B),
              "knn-weighted": (KNNClassifier(k, p, alpha, w), A, B),
              "softmax": (SoftmaxClassifier(cfg, seed=seed), Az, Bz)}
    out = {}
    for name, (model, train_part, test_part) in models.items():
        model.fit(train_part, y[tr])
        t = time.perf_counter()
        pred = model.predict(test_part)
        out[name] = (pred, (time.perf_counter() - t) * 1000 / len(te))
    net = best_net(Az, y[tr], cfg, seed)
    t = time.perf_counter()
    out["mlp"] = (net.predict(Bz), (time.perf_counter() - t) * 1000 / len(te))
    extra = {**params, "weights": w.tolist(), "hidden": net.hidden, "lr": net.lr, "dropout": net.dropout,
             "table": table, "net_history": net.history, "net_best": net.best_epoch}
    return out, extra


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
