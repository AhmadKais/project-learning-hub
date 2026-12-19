import numpy as np
import pytest

import config
from data_access.db import Database
from data_access.wine_repository import WineRepository
from ml.analysis import correlations
from ml.loader import outliers
from tests.conftest import real_wine


def test_correlation_by_hand():
    X = np.array([[1.0, 5], [2, 3], [3, 1]])
    assert correlations(X, np.array([4, 5, 6])) == pytest.approx([1, -1])


def test_outliers_found():
    X = np.zeros((100, 12))
    X[5, 4] = 50
    assert outliers(X, config) == [(5, "chlorides", 50.0)]


def test_share_of_copies():
    repo = WineRepository(Database(":memory:"))
    repo.add_many(np.array([real_wine()] * 4), [5, 5, 5, 5], np.array([-1, 0, 0, 0]))
    assert repo.duplicates() == {"duplicates": 3, "pct": 75.0}
