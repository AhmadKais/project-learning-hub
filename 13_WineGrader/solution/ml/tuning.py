"""The grid of the proposal, measured by inner cross-validation on the training part only."""
import numpy as np

from ml.callbacks import EarlyStopping
from ml.fold_distances import FoldDistances, mean_score
from ml.folds import stratified_kfold
from ml.scaler import make_scaler


def scaled_folds(X, y, scaling, p, cfg, seed):
    fds = []
    for tr, va in stratified_kfold(y, cfg.INNER_FOLDS, seed):
        s = make_scaler(scaling).fit(X[tr])       # the scaler sees the inner training part only
        fds.append(FoldDistances(s.transform(X[tr]), y[tr], s.transform(X[va]), y[va],
                                 np.ones(X.shape[1]), p, max(cfg.KS)))
    return fds


def sweep_k(fds, alpha, cfg, nears):
    rows = []
    stopper = EarlyStopping("macro_f1", "max", patience=cfg.K_PATIENCE)
    for k in cfg.KS:
        f1, recall_high = mean_score(fds, k, alpha, nears)
        rows.append({"k": k, "macro_f1": f1, "recall_high": recall_high})
        stopper.on_end(k, rows[-1])
        if stopper.stop:
            break
    return rows


def choose(table, near_best):
    """Among the settings within near_best of the best F1, take the best recall of high wines."""
    top = max(r["macro_f1"] for r in table)
    close = [r for r in table if r["macro_f1"] >= top - near_best]
    return max(close, key=lambda r: (r["recall_high"], r["macro_f1"]))


def tune_knn(X, y, cfg, seed=0):
    table = []
    for scaling in cfg.SCALINGS:
        for p in cfg.PS:
            fds = scaled_folds(X, y, scaling, p, cfg, seed)
            nears = [f.nearest() for f in fds]
            for alpha in cfg.ALPHAS:
                for row in sweep_k(fds, alpha, cfg, nears):
                    table.append({"scaling": scaling, "p": p, "alpha": alpha, **row})
    return choose(table, cfg.NEAR_BEST), table
