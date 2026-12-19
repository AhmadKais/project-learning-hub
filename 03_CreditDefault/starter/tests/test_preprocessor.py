import numpy as np
import pytest

import config
from ml.preprocess import Preprocessor, signed_log, split
from tests.conftest import make_customers


def test_signed_log_keeps_credits_negative():
    assert signed_log(np.array([0.0, 9.0, -9.0])).tolist() == pytest.approx([0, np.log(10), -np.log(10)])


def test_features_and_names():
    X, _ = make_customers(50)
    names, F = Preprocessor(config, trend=False, sensitive=True).raw_features(X)
    assert len(names) == 28 and F.shape == (50, 28)
    assert names[:2] == ["LIMIT_BAL", "BILL_AMT1"] and "EDUCATION=other" in names and "SEX=female" in names
    names, F = Preprocessor(config, trend=True, sensitive=False).raw_features(X)
    assert len(names) == 26 and "SEX=female" not in names and names[-1] == "bill_to_limit"


def test_one_hot_has_one_one():
    X, _ = make_customers(50)
    names, F = Preprocessor(config).raw_features(X)
    edu = [i for i, n in enumerate(names) if n.startswith("EDUCATION=")]
    assert np.all(F[:, edu].sum(axis=1) == 1)


def test_scaling_comes_from_train_only():
    X, _ = make_customers(200)
    pre = Preprocessor(config).fit(X[:100])
    assert np.allclose(pre.transform(X[:100]).mean(axis=0), 0, atol=1e-9)
    assert not np.allclose(pre.transform(X[100:]).mean(axis=0), 0, atol=1e-3)


def test_trend_features():
    X, _ = make_customers(3)
    X[0, 5:11] = [3, 0, 0, 0, 0, 0]          # 3 months late now, on time before
    names, F = Preprocessor(config, trend=True).raw_features(X)
    row = dict(zip(names, F[0]))
    assert row["delay_trend"] == 3 and row["months_late"] == 1


def test_save_and_load():
    X, _ = make_customers(80)
    pre = Preprocessor(config, trend=True, sensitive=False).fit(X)
    again = Preprocessor.from_dict(pre.to_dict(), config)
    assert np.allclose(again.transform(X), pre.transform(X))


def test_split_70_15_15():
    tr, va, te = split(1000, (0.7, 0.15, 0.15), 42)
    assert (len(tr), len(va), len(te)) == (700, 150, 150)
    assert len(set(tr) | set(va) | set(te)) == 1000
    assert np.array_equal(tr, split(1000, (0.7, 0.15, 0.15), 42)[0])
