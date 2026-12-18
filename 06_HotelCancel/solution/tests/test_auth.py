from data_access.db import connect
from data_access.repositories import UserRepository
from server.auth import Auth, hash_password


def make_auth(tmp_path):
    users = UserRepository(connect(tmp_path / "t.db"))
    users.add("dana", hash_password("secret123"))
    return Auth(users, max_fails=5, lock_minutes=15)


def test_right_and_wrong_password(tmp_path):
    auth = make_auth(tmp_path)
    assert auth.login("dana", "secret123")["name"] == "dana"
    assert auth.login("dana", "nope") is None
    assert auth.login("nobody", "x") is None


def test_locked_after_five_fails(tmp_path):
    auth = make_auth(tmp_path)
    for _ in range(5):
        auth.login("dana", "nope", now=1000)
    assert auth.login("dana", "secret123", now=1001) is None
    assert auth.login("dana", "secret123", now=1000 + 15 * 60 + 1) is not None


def test_password_is_not_stored_plain(tmp_path):
    users = UserRepository(connect(tmp_path / "t.db"))
    users.add("x", hash_password("pw"))
    assert users.get("x")["password_hash"].startswith("$2")
