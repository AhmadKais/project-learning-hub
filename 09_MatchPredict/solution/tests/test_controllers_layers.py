import ast
from pathlib import Path

import pytest

from controllers.client_controller import ClientController
from controllers.match_client import ServerError
from controllers.train_controller import TrainController
from data_access.db import Database
from ml.bundle import load_bundle

ROOT = Path(__file__).parent.parent


def imports(folder):
    names = set()
    for path in (ROOT / folder).glob("*.py"):
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            if isinstance(node, ast.Import):
                names |= {a.name.split(".")[0] for a in node.names}
            elif isinstance(node, ast.ImportFrom):
                names.add(node.module.split(".")[0])
    return names


def test_ml_knows_no_windows_no_network_no_sql():
    assert not imports("ml") & {"tkinter", "socket", "ssl", "sqlite3", "views", "server", "controllers"}


def test_views_never_open_sockets_or_sql():
    assert not imports("views") & {"socket", "ssl", "sqlite3", "data_access", "server"}


def test_every_file_is_short():
    for path in ROOT.rglob("*.py"):
        if ".venv" not in path.parts:
            assert len(path.read_text(encoding="utf-8").splitlines()) <= 120, path


class FakeClient:
    def __init__(self, host, port, cafile):
        self.sent = []

    def login(self, name, password):
        if password != "ok":
            raise ServerError("unauthorized", "wrong name or password")
        return "journalist"

    def ratings(self):
        return [["Spain", 2100], ["Israel", 1700], ["Norway", 1900]]

    def predict(self, home, away, neutral):
        self.sent.append((home, away, neutral))
        return {"home_win": 0.5}

    def simulate(self, groups, runs):
        self.sent.append((groups, runs))
        return {"chances": []}

    def close(self):
        pass


def test_client_controller_checks_before_sending(cfg):
    c = ClientController(cfg, FakeClient)
    with pytest.raises(ServerError, match="wrong"):
        c.login("", "dana", "bad")
    assert c.login("", "dana", "ok") == "journalist" and c.teams == ["Israel", "Norway", "Spain"]
    with pytest.raises(ServerError, match="list"):
        c.predict("Israel", "Narnia", False)
    with pytest.raises(ServerError, match="whole number"):
        c.simulate("Spain, Israel", "many")
    with pytest.raises(ServerError, match="Atlantis"):
        c.simulate("Spain, Atlantis", "10")
    c.predict("Israel", "Norway", False)
    c.simulate(" Spain , Israel \n\n Norway", "10")
    assert c.client.sent == [("Israel", "Norway", False), ([["Spain", "Israel"], ["Norway"]], 10)]
    assert "Check the fields" in c.message(ServerError("bad_field", "x"))
    c.message(ServerError("unauthorized", "log in again"))         # the token is too old
    assert c.client is None                                         # so the window asks to log in again


def test_sample_groups_file(cfg):
    text = ClientController(cfg).sample_groups(cfg.ROOT / "data" / "worldcup_2022.json")
    assert len(text.splitlines()) == 8 and text.startswith("Qatar, Ecuador")


def test_train_controller_end_to_end(cfg, tmp_path):
    """Trains on the real matches (a few seconds): run saved, epochs logged, ratings stored, bundle written."""
    t = TrainController(cfg, Database(tmp_path / "t.db"))
    t.train(40, 100, "same K", 1.0)
    messages = []
    while not t.q.empty():
        messages.append(t.q.get())
    assert messages[0][0] == "epoch" and messages[-1][0] == "done"
    run = t.runs.all()[0]
    assert run["k"] == 40 and run["val_logloss"] < 0.95
    assert len(t.runs.epochs(run["id"])) == len(messages) - 1
    assert t.ratings.history("Israel")[-1]["rating"] > 1000
    assert "Spain" in load_bundle(cfg.BUNDLE_DIR)[0]["ratings"]


def test_train_error_reaches_the_window(cfg, tmp_path):
    cfg.MATCHES_CSV = tmp_path / "missing.csv"
    t = TrainController(cfg, Database(tmp_path / "t.db"))
    t.train(40, 100, "same K", 1.0)
    assert t.q.get()[0] == "error"
