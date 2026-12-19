import ast
import csv
from pathlib import Path

import pytest

from controllers.credit_client import ServerError
from controllers.desk_controller import DeskController
from controllers.train_controller import TrainController
from data_access.db import Database
from ml.bundle import load_bundle
from ml.pipeline import default_settings
from tests.conftest import customer, make_customers, write_csv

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


def test_views_only_draw():
    assert not imports("views") & {"socket", "ssl", "sqlite3", "data_access", "server", "ml"}


def test_every_file_is_short():
    for path in ROOT.rglob("*.py"):
        assert len(path.read_text(encoding="utf-8").splitlines()) <= 120, path


class FakeClient:
    def __init__(self, host, port, cafile):
        self.sent = []

    def login(self, name, password):
        if password != "ok":
            raise ServerError("unauthorized", "wrong name or password")
        return "agent"

    def score(self, c, ref):
        self.sent.append((c, ref))
        return {"risk": 0.5}

    def export(self):
        return [{"customer_ref": "C00001", "risk": 0.9, "reasons": ["2 months late now"], "contacted_by": None}]

    def close(self):
        pass


def test_desk_controller(cfg, tmp_path):
    desk = DeskController(cfg, FakeClient)
    with pytest.raises(ServerError, match="wrong"):
        desk.login("", "dana", "bad")
    assert desk.login("", "dana", "ok") == "agent"
    texts = {k: f"{v:,}" for k, v in customer().items()}          # "50,000" is fine
    desk.score(texts, " C00042 ")
    assert desk.client.sent[0] == (customer(), "C00042")
    with pytest.raises(ServerError) as e:
        desk.score({**texts, "BILL_AMT3": "lots"})
    assert e.value.field == "BILL_AMT3"
    assert desk.export(tmp_path / "list.csv") == 1
    rows = list(csv.reader(open(tmp_path / "list.csv", encoding="utf-8")))
    assert rows[1][:3] == ["C00001", "0.9", "2 months late now"]
    desk.message(ServerError("unauthorized", "log in again"))      # the token is too old
    assert desk.client is None                                      # so the window asks to log in again


def test_train_controller_end_to_end(cfg, tmp_path):
    cfg.DATA_CSV = write_csv(tmp_path / "c.csv", *make_customers(600))
    t = TrainController(cfg, Database(tmp_path / "t.db"))
    t.train({**default_settings(cfg), "hidden": 4})
    messages = []
    while not t.q.empty():
        messages.append(t.q.get())
    assert messages[0][:2] == ("epoch", "logistic") and messages[-1][0] == "done"
    assert {r["model"] for r in t.runs.all()} == {"logistic", "network"}
    assert len(t.runs.epochs(t.runs.all()[0]["id"])) > 0
    assert load_bundle(cfg.BUNDLE_DIR)[0]["threshold"] == messages[-1][3]
    data = t.chart_data()
    assert set(data["roc"]) == {"logistic", "network"} and len(data["cost"]) == 99


def test_train_error_reaches_the_window(cfg, tmp_path):
    cfg.DATA_CSV = tmp_path / "missing.csv"
    t = TrainController(cfg, Database(tmp_path / "t.db"))
    t.train(default_settings(cfg))
    assert t.q.get()[0] == "error"
