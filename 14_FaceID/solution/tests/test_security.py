import re
from pathlib import Path

ROOT = Path(__file__).parent.parent


def imports(folder):
    text = "\n".join(p.read_text(encoding="utf-8") for p in (ROOT / folder).glob("*.py"))
    return set(re.findall(r"^\s*(?:import|from)\s+(\w+)", text, re.M))


def test_ml_knows_nothing_about_screens_networks_or_sql():
    assert not imports("ml") & {"tkinter", "socket", "ssl", "sqlite3", "data_access", "server", "views"}


def test_no_pickle_anywhere():
    for p in ROOT.rglob("*.py"):
        if "tests" not in p.parts:
            text = p.read_text(encoding="utf-8")
            assert "import pickle" not in text and "allow_pickle=True" not in text, p


def test_every_numpy_load_refuses_pickle():
    for p in (ROOT / "ml").glob("*.py"):
        for call in re.findall(r"np\.load\(([^)]*)\)", p.read_text(encoding="utf-8")):
            assert "allow_pickle=False" in call, (p.name, call)


def test_the_server_never_saves_an_image():
    schema = (ROOT / "data_access" / "schema.sql").read_text(encoding="utf-8")
    requests = schema.split("CREATE TABLE IF NOT EXISTS requests")[1]
    assert "BLOB" not in requests and "image" not in requests.split(");")[0]


def test_five_wrong_passwords_lock_the_name():
    from data_access.db import Database
    from data_access.repositories import UserRepository
    from server.auth import hash_password
    from server.controller import IdController
    users = UserRepository(Database(":memory:"))
    users.add("ryan", *hash_password("good-pass-1"), "operator")
    c = IdController(users, None, ROOT / "no-bundle-here")
    for _ in range(5):
        assert c.login({"name": "ryan", "password": "wrong"}, {})["message"] == "wrong name or password"
    assert "too many" in c.login({"name": "ryan", "password": "good-pass-1"}, {})["message"]
    assert users.fails_since("ryan", 0) == 5
