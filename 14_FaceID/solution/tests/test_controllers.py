import queue

import numpy as np
import pytest

from controllers.camera_controller import CameraController
from controllers.train_controller import LiveChart, TrainController
from data_access.db import Database
from data_access.repositories import UserRepository
from server.auth import hash_password


class FakeClient:
    def __init__(self, host, port, cafile):
        self.sent = []

    def login(self, name, password):
        return "operator"

    def model(self):
        return {"version": "fid-1.0", "k": 50, "people": 40}

    def identify(self, jpeg):
        self.sent.append(jpeg)
        return {"result": "person_07", "confidence": 0.91}


def test_camera_controller_connects_and_sends_jpeg_only(cfg, tmp_path):
    c = CameraController(cfg, make_client=FakeClient)
    role, model = c.connect("127.0.0.1", "op", "x")
    assert role == "operator" and model["k"] == 50
    (tmp_path / "a.png").write_bytes(b"png")
    with pytest.raises(ValueError, match="JPEG"):
        c.identify_file(tmp_path / "a.png")
    (tmp_path / "a.jpg").write_bytes(b"\xff\xd8\xff...")
    assert c.identify_file(tmp_path / "a.jpg")["result"] == "person_07"


def test_train_controller_login_is_for_admins(cfg):
    db = Database(":memory:")
    UserRepository(db).add("op", *hash_password("p"), "operator")
    UserRepository(db).add("boss", *hash_password("p"), "admin")
    c = TrainController(cfg, db)
    assert not c.login("op", "p") and not c.login("boss", "wrong") and c.login("boss", "p")


def test_train_controller_adds_a_person_with_consent(cfg):
    c = TrainController(cfg, Database(":memory:"))
    c.add_person("  Dana ", True, [np.full((64, 64), 90, np.uint8)] * 10)
    assert c.people_rows()[0]["name"] == "dana"
    c.delete_person("dana")
    assert c.people_rows() == []


def test_live_chart_sends_epochs_to_the_queue():
    q = queue.Queue()
    LiveChart(q).on_epoch_end(1, {"val_loss": 1.0}, None)
    assert q.get_nowait() == ("epoch", {"val_loss": 1.0})
