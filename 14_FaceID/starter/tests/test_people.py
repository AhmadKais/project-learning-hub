import sqlite3

import numpy as np
import pytest

from data_access.db import Database
from data_access.people_store import ConsentError, PeopleStore
from data_access.repositories import PeopleRepository

FACES = [np.full((64, 64), 100 + i, np.uint8) for i in range(10)]


@pytest.fixture
def store(tmp_path):
    return PeopleStore(PeopleRepository(Database(":memory:")), tmp_path / "consented")


def test_no_photos_without_consent(store):
    with pytest.raises(ConsentError):
        store.add("dana", False, FACES)
    assert not store.folder.exists()


def test_exactly_ten_photos_and_a_safe_name(store):
    with pytest.raises(ValueError, match="10"):
        store.add("dana", True, FACES[:9])
    with pytest.raises(ValueError, match="name"):
        store.add("../dana", True, FACES)


def test_add_saves_ten_photos_and_a_row(store):
    store.add("dana", True, FACES)
    assert len(list((store.folder / "dana").glob("*.png"))) == 10
    row = store.people.all()[0]
    assert row["name"] == "dana" and row["source"] == "consented" and row["consent_date"]
    with pytest.raises(ValueError, match="exists"):
        store.add("dana", True, FACES)


def test_delete_removes_the_photos_too(store):
    store.add("dana", True, FACES)
    store.delete("dana")
    assert not (store.folder / "dana").exists() and store.people.all() == []


def test_the_database_itself_refuses_a_photo_without_consent():
    db = Database(":memory:")
    with pytest.raises(sqlite3.IntegrityError):
        db.write("INSERT INTO people (name, source, photos, created_at) VALUES ('x', 'consented', 10, 'now')")
