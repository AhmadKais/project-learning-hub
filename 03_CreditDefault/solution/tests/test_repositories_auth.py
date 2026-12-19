import pytest

from data_access.db import Database
from data_access.repositories import RunRepository, ScoreRepository, UserRepository
from server.auth import Auth, hash_password


@pytest.fixture
def db():
    return Database(":memory:")


def test_runs_and_epochs(db):
    runs = RunRepository(db)
    run = runs.start("network", {"hidden": 8})
    runs.add_epoch(run, {"epoch": 1, "train_loss": 0.5, "val_loss": 0.6, "train_auc": 0.7, "val_auc": 0.68})
    runs.finish(run, 0.78, 0.33)
    assert runs.all()[0]["threshold"] == 0.33 and len(runs.epochs(run)) == 1
    with pytest.raises(Exception):
        runs.start("tree", {})                       # CHECK: only logistic or network


def test_risk_list_is_the_top_ten_percent(db):
    scores = ScoreRepository(db)
    scores.save_many([(f"C{i:03d}", i / 100, i > 50, ["late"], "v1") for i in range(40)])
    rows = scores.risk_list(0.10)
    assert [r["customer_ref"] for r in rows] == ["C039", "C038", "C037", "C036"] and rows[0]["reasons"] == ["late"]


def test_contacted_only_once_and_kept_after_a_new_score(db):
    scores = ScoreRepository(db)
    scores.save_many([("C001", 0.9, True, ["a"], "v1")])
    assert scores.mark_contacted("C001", "dana") and not scores.mark_contacted("C001", "eli")
    scores.save_many([("C001", 0.7, True, ["b"], "v2")])
    row = scores.find("C001")
    assert row["risk"] == 0.7 and row["contacted_by"] == "dana"


def test_exports_are_logged(db):
    users = UserRepository(db)
    users.log_export("dana", 450)
    assert users.exports()[0]["rows"] == 450


class Clock:
    now = 1000.0

    def __call__(self):
        return self.now


def test_password_hash():
    h = hash_password("goodpass1")
    assert h.startswith("$2") and "goodpass1" not in h and h != hash_password("goodpass1")


def test_login_lock_and_token_expiry(db, cfg):
    users, clock = UserRepository(db), Clock()
    users.add("dana", hash_password("goodpass1"), "agent")
    auth = Auth(users, cfg, clock)
    token, role = auth.login("dana", "goodpass1")
    assert role == "agent" and auth.who(token) == ("dana", "agent")
    for _ in range(5):
        assert auth.login("dana", "wrong")[1] == "wrong"
    assert auth.login("dana", "goodpass1") == (None, "locked")
    clock.now += 16 * 60
    assert auth.login("dana", "goodpass1")[0] is not None
    clock.now += 61 * 60
    assert auth.who(token) is None and auth.who(None) is None


def test_unknown_user(db, cfg):
    assert Auth(UserRepository(db), cfg).login("nobody", "x") == (None, "wrong")
