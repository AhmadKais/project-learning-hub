import shutil
import socket
import threading
import time

import pytest

from controllers.match_client import MatchClient, ServerError
from data_access.db import Database
from data_access.repositories import PredictionRepository, UserRepository
from ml.bundle import load_bundle
from server.auth import Auth, hash_password
from server.controller import MatchController
from server.match_server import MatchServer

pytestmark = pytest.mark.skipif(shutil.which("openssl") is None, reason="openssl needed")
GROUPS = [["Red", "Blue", "Green", "Gold"], ["Grey", "Pink", "White", "Black"]]


def start_server(cfg, cert, with_model, bundle_dir=None):
    if with_model:
        shutil.copytree(bundle_dir, cfg.SERVER_BUNDLE)
    db = Database(":memory:")
    users = UserRepository(db)
    users.add("dana", *hash_password("goodpass1"), "journalist")
    users.add("boss", *hash_password("bosspass1"), "admin")
    cfg.CERT, cfg.KEY, cfg.MAX_PER_SECOND = cert, cert.with_name("k.pem"), 1000
    controller = MatchController(Auth(users, cfg), PredictionRepository(db), cfg, cfg.SERVER_BUNDLE)
    s = MatchServer(controller, cfg, port=0)
    s.start()
    threading.Thread(target=s.serve_forever, daemon=True).start()
    return s


@pytest.fixture
def server(cfg, cert, bundle_dir):
    s = start_server(cfg, cert, True, bundle_dir)
    yield s
    s.close()


def login(server, name="dana", password="goodpass1"):
    c = MatchClient("127.0.0.1", server.port, server.cfg.CERT)
    c.login(name, password)
    return c


def test_predict_ratings_history(server):
    c = login(server)
    p = c.predict("Red", "Pink", True)
    assert p["home_win"] > 0.5 and p["model_version"].startswith("mp-1.0-")
    assert c.ratings()[0][0] == "Red" and c.history()[0]["match"] == "Red - Pink"


def test_bad_requests(server):
    c = login(server)
    for call, word in [(lambda: c.predict("Red", "Atlantis", True), "unknown team"),
                       (lambda: c.predict("Red", "Red", True), "itself"),
                       (lambda: c.send("predict", home="Red", away="Pink", neutral="yes"), "neutral"),
                       (lambda: c.simulate([["Red", "Blue", "Green", "Gold"]] * 2, 10), "once"),
                       (lambda: c.simulate([GROUPS[0], ["Grey", "Pink", "Red", "Blue"]], 60_000), "runs"),
                       (lambda: c.send("format_disk"), "unknown command")]:
        with pytest.raises(ServerError, match=word):
            call()


def test_login_and_roles(server, bundle_dir):
    with pytest.raises(ServerError, match="wrong"):
        login(server, password="nope")
    with pytest.raises(ServerError, match="log in"):
        MatchClient("127.0.0.1", server.port, server.cfg.CERT).ratings()
    with pytest.raises(ServerError, match="admins"):
        login(server).deploy(bundle_dir)


def test_end_to_end(server, bundle_dir):
    """Deploy, predict, a new result moves the ratings, then simulate - all through the server."""
    admin = login(server, "boss", "bosspass1")
    assert admin.deploy(bundle_dir)["model_version"].startswith("mp-1.0-")
    c = login(server)
    before = c.predict("Pink", "Red", False)["elo"]["Pink"]
    new = admin.result("Pink", "Red", 2, 0, False)["ratings"]["Pink"]
    saved = load_bundle(server.cfg.SERVER_BUNDLE)[0]["ratings"]["Pink"]        # a restart keeps the new rating
    assert new > before and round(saved) == new and c.history()[0]["result"] == "home"
    chances = c.simulate(GROUPS, 2000)["chances"]
    assert chances[0][0] == "Red" and abs(sum(x for _, x in chances) - 1) < 1e-3


def test_bad_bundle_refused_old_model_stays(server, bundle_dir, tmp_path):
    shutil.copytree(bundle_dir, tmp_path / "bad")
    (tmp_path / "bad" / "model.json").write_text("{}", encoding="utf-8")
    with pytest.raises(ServerError, match="refused"):
        login(server, "boss", "bosspass1").deploy(tmp_path / "bad")
    assert login(server).predict("Red", "Blue", True)["model_version"].startswith("mp-1.0-")


def test_no_model_yet(cfg, cert):
    with pytest.raises(ServerError, match="no model"):
        login(start_server(cfg, cert, False)).predict("Red", "Blue", True)


def test_too_big_and_plain_tcp(server):
    c = login(server)
    with pytest.raises(ServerError, match="too big"):
        c.send("predict", home="x" * 9000, away="Red", neutral=True)
    raw = socket.create_connection(("127.0.0.1", server.port), timeout=5)
    raw.sendall(b'{"cmd": "ratings"}\n')
    try:
        answer = raw.recv(100)
    except ConnectionResetError:
        answer = b""
    raw.close()
    assert b"top" not in answer       # no TLS -> no data


def test_reconnects_after_idle_timeout(server):
    server.cfg.TIMEOUT = 0.3
    c = login(server)
    time.sleep(0.6)
    assert c.ratings()[0][0] == "Red"
