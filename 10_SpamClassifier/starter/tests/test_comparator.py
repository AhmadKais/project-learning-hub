import numpy as np

from model.comparator import ModelComparator, stratified_folds


def test_cross_validate_mean_std(cfg, small):
    texts, y = small
    seen = []
    out = ModelComparator(cfg, folds=3).cross_validate(texts, y, on_fold=lambda k, f: seen.append(k))
    assert seen == [1, 2, 3]
    for name in ("naive_bayes", "logreg"):
        mean, std = out[name]["f1"]
        assert 0.6 < mean <= 1.0 and 0 <= std < 0.2


def test_folds_are_stratified():
    y = np.array([0] * 90 + [1] * 10)
    folds = stratified_folds(y, 5)
    tests = np.concatenate([te for _, te in folds])
    assert sorted(tests) == list(range(100))  # every row is in a test part once
    assert all(y[te].sum() == 2 for _, te in folds)
