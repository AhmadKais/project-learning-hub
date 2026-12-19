import pytest

from data_access.db import Database
from data_access.repositories import PredictionRepository, RatingRepository, RunRepository, UserRepository
from server.auth import Auth, hash_password


@pytest.fixture
def db():
    return Database(":memory:")


def test_runs_and_epochs_cascade(db):
    runs = RunRepository(db)
    run = runs.start(40, 100, "same K", 1.0)
    runs.add_epoch(run, {"epoch": 1, "train_loss": 1.0, "val_loss": 1.1})
    runs.finish(run, 0.89)
    assert runs.all()[0]["val_logloss"] == 0.89 and len(runs.epochs(run)) == 1
    db.write("DELETE FROM runs WHERE id = ?", (run,))
    assert runs.epochs(run) == []


def test_bad_values_are_refused(db):
    with pytest.raises(Exception):
        RunRepository(db).start(-5, 100, "same K", 1.0)


def test_top_query_takes_each_teams_last_rating(db):
    ratings = RatingRepository(db)
    ratings.replace_all([("Spain", "2020-01-01", 2000), ("Spain", "2024-01-01", 1900),
                         ("Israel", "2024-02-01", 1700), ("Brazil", "2023-05-01", 1950)])
    assert [r["team"] for r in ratings.top(2)] == ["Brazil", "Spain"]
    assert [r["rating"] for r in ratings.history("Spain")] == [2000, 1900]


def test_predictions_get_their_result(db):
    preds = PredictionRepository(db)
    answer = {"home_win": 0.5, "draw": 0.3, "away_win": 0.2, "model_version": "mp-1.0"}
    preds.add("dana", "Israel", "Norway", False, answer)
    preds.set_result("Israel", "Norway", "draw")
    assert preds.mine("dana")[0]["result"] == "draw" and preds.mine("other") == []


class Clock:
    now = 1000.0

    def __call__(self):
        return self.now


def test_password_is_salted():
    assert hash_password("secret123") != hash_password("secret123")
    salt, digest = hash_password("secret123")
    assert hash_password("secret123", salt) == (salt, digest) and "secret" not in digest


def test_login_lock_and_token_expiry(db, cfg):
    users, clock = UserRepository(db), Clock()
    users.add("dana", *hash_password("goodpass1"), "journalist")
    auth = Auth(users, cfg, clock)
    token, role = auth.login("dana", "goodpass1")
    assert role == "journalist" and auth.who(token) == ("dana", "journalist")
    for _ in range(5):
        assert auth.login("dana", "wrong")[1] == "wrong"
    assert auth.login("dana", "goodpass1") == (None, "locked")
    clock.now += 16 * 60
    assert auth.login("dana", "goodpass1")[0] is not None
    clock.now += 61 * 60
    assert auth.who(token) is None and auth.who(None) is None


def test_unknown_user_is_just_wrong(db, cfg):
    assert Auth(UserRepository(db), cfg).login("nobody", "x") == (None, "wrong")
