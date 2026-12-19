import sqlite3

import numpy as np
import pytest

import config
from data_access.db import Database
from data_access.wine_repository import FEATURE_COLUMNS, WineRepository
from tests.conftest import real_wine


@pytest.fixture
def db():
    return Database(":memory:")


def test_columns_follow_the_contract():
    assert FEATURE_COLUMNS == config.FEATURES


def test_copies_and_unapproved_never_train(db):
    repo = WineRepository(db)
    X = np.array([real_wine(), real_wine(alcohol=12), real_wine()])
    ids = repo.add_many(X, [5, 7, 5], np.array([-1, -1, 0]))
    assert db.read("SELECT dup_of FROM wines WHERE id = ?", (ids[2],))[0]["dup_of"] == ids[0]
    manual = repo.add_manual(real_wine(alcohol=11), 6, True)
    train_ids, Xt, y = repo.training_set()
    assert train_ids.tolist() == ids[:2] and y.tolist() == [0, 2]
    assert repo.waiting()[0]["flagged"] == 1
    repo.approve(manual)
    assert len(repo.training_set()[0]) == 3


def test_check_constraint(db):
    with pytest.raises(sqlite3.IntegrityError):
        WineRepository(db).add_many(np.array([real_wine(ph=15)]), [5], np.array([-1]))
