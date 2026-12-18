"""5-fold cross-validation grouped by domain, and the grid of the proposal."""
import time

import numpy as np

from phishguard.ml.callbacks import EarlyStopping
from phishguard.ml.evaluator import metrics
from phishguard.ml.forest import create_model
from phishguard.ml.scaler import Scaler
from phishguard.ml.trainer import Trainer

GRID = ([("logistic_regression", {"lr": lr, "reg": reg})
         for lr in [0.001, 0.01, 0.1] for reg in [0, 0.001, 0.01, 0.1]]
        + [("random_forest", {"n_trees": n, "max_depth": d})
           for n in [50, 100, 300] for d in [6, 12, None]])


def domain_folds(domains, k=5, seed=42):
    """Every domain goes to one fold, so no site is in train and test of the same fold."""
    raise NotImplementedError("stage 5")


def run_fold(name, params, X, y, train, test, epochs=60):
    scaler = Scaler().fit(X[train])
    Xtr, Xte = scaler.transform(X[train]), scaler.transform(X[test])
    model = create_model(name, **params)
    if name == "logistic_regression":
        Trainer(model, [EarlyStopping(10)], epochs).fit(Xtr, y[train], Xte, y[test])
    else:
        model.fit(Xtr, y[train])
    return metrics(y[test], model.predict_proba(Xte))


def cross_validate(name, params, X, y, domains, k=5):
    raise NotImplementedError("stage 5")


def tune(X, y, domains, on_result=print):
    results = []
    for name, params in GRID:
        r = cross_validate(name, params, X, y, domains)
        results.append((name, params, r))
        on_result(f"{name:20s} {str(params):34s} F1 {r['f1'][0]:.3f} ± {r['f1'][1]:.3f}"
                  f"   P {r['precision'][0]:.3f}  R {r['recall'][0]:.3f}  {r['seconds']:.1f}s")
    return results
