import re
from pathlib import Path

import pytest

from controllers.app_controller import AppController
from ml.errors import WineGraderError
from tests.conftest import real_wine

ROOT = Path(__file__).parents[1]


class FakeClient:
    def __init__(self, host, port, cafile, key):
        self.key, self.sent = key, []

    def model_info(self):
        if self.key != "good":
            raise WineGraderError("unknown access key")
        return {"model_version": "wg-1.0"}

    def grade(self, wine):
        self.sent.append(wine)
        return {"grade": "low"}

    def add_wine(self, wine, quality):
        return {"pending_id": 1, "flagged": False, "quality": quality}


def test_connect(cfg):
    c = AppController(cfg, FakeClient)
    with pytest.raises(WineGraderError, match="type"):
        c.connect("", "  ")
    with pytest.raises(WineGraderError, match="unknown"):
        c.connect("", "bad")
    assert c.connect("", "good")["model_version"] == "wg-1.0"


def test_parse_the_boxes(cfg):
    c = AppController(cfg, FakeClient)
    c.connect("", "good")
    texts = [str(v) for v in real_wine()]
    texts[1] = "0,7"                                   # a comma is fine
    assert c.grade(texts)["grade"] == "low" and c.client.sent[0][1] == 0.7
    texts[4] = "abc"
    with pytest.raises(WineGraderError, match="chlorides"):
        c.grade(texts)
    with pytest.raises(WineGraderError, match="quality"):
        c.add_wine([str(v) for v in real_wine()], "seven")


def sources(*folders):
    return [(p, p.read_text(encoding="utf-8")) for f in folders for p in (ROOT / f).glob("*.py")]


def test_layers():
    for path, text in sources("ml", "data_access", "server", "controllers"):
        assert "tkinter" not in text, path
    for path, text in sources("ml", "data_access", "views"):
        assert not re.search(r"^import socket", text, re.M), path
    for path, text in sources("ml", "data_access", "server", "controllers", "views", "."):
        assert not re.search(r"^import pickle|allow_pickle=True", text, re.M), path


def test_sql_uses_parameters():
    for path, text in sources("data_access"):
        for line in text.splitlines():
            if "execute" in line or "read(" in line or "write(" in line:
                assert not re.search(r"\{(name|key|wine|value|quality)", line), (path, line)
