import numpy as np

import ml.evaluation as ev
from ml.evaluation import MODELS, nested_cv


def test_outer_test_fold_is_never_seen(wines, cfg, monkeypatch):
    X, y = wines
    X = X.copy()
    X[:, 0] = np.arange(len(X))          # the row number, to see which rows reach each step
    seen = {"tune_knn": [], "learn_weights": []}

    def spy(name):
        real = getattr(ev, name)

        def call(A, b, *args, **kw):
            seen[name].append(len(A))
            seen[name + " rows"] = seen.get(name + " rows", []) + [A[:, 0].copy()]
            return real(A, b, *args, **kw)
        return call

    for name in seen:
        monkeypatch.setattr(ev, name, spy(name))
    results, folds = nested_cv(X, y, cfg)
    for f, fold in enumerate(folds):
        assert not set(fold["test"]) & set(seen["tune_knn rows"][f].astype(int))
        assert seen["learn_weights"][f] == len(X) - len(fold["test"])   # the training fold only
    assert set(results) == set(MODELS) and len(results["knn-weighted"]) == cfg.OUTER_FOLDS


def test_models_beat_the_majority(wines, cfg):
    results, _ = nested_cv(*wines, cfg)
    f1 = {m: np.mean([r["macro_f1"] for r in results[m]]) for m in MODELS}
    assert f1["majority"] < 0.3
    assert f1["knn-weighted"] > f1["majority"] + 0.2 and f1["mlp"] > f1["majority"] + 0.2
