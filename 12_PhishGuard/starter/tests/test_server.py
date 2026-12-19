import json
import shutil
import socket
import ssl
import threading
import time
import types

import pytest

import config
from make_cert import make_cert
from phishguard.controllers.scan_client import ScanClient, ServerError
from phishguard.data.database import Database
from phishguard.data.repositories import KeyRepository, ScanRepository
from phishguard.ml.predictor import Predictor
from phishguard.server.commands import Commands
from phishguard.server.keys import key_hash
from phishguard.server.socket_server import SocketServer

pytestmark = pytest.mark.skipif(shutil.which("openssl") is None, reason="openssl needed")
ADMIN = "admin-key-only-for-the-tests"


@pytest.fixture(scope="module")
def server(small_bundle, tmp_path_factory):
    tmp = tmp_path_factory.mktemp("srv")
    cfg = types.SimpleNamespace(**{k: getattr(config, k) for k in dir(config) if k.isupper()})
    cfg.CERT, cfg.KEY, cfg.BUNDLE_DIR = tmp / "c.pem", tmp / "k.pem", tmp / "bundle"
    make_cert(cfg.CERT, cfg.KEY)
    db = Database.get(":memory:")
    keys = KeyRepository(db)
    keys.add("liraz", key_hash("liraz-key-123"), "client")
    keys.add("boss", key_hash(ADMIN), "admin")
    commands = Commands(ScanRepository(db), keys, cfg, Predictor(small_bundle))
    srv = SocketServer(commands, cfg, port=0)
    srv.start()
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    yield cfg, srv.port
    srv.close()


def client(server, key="liraz-key-123"):
    cfg, port = server
    return ScanClient("127.0.0.1", port, cfg.CERT, key)


def test_scan_feedback_history_stats(server):
    c = client(server)
    r = c.scan("http://www.paypal.com@192.168.4.7/verify-account/login.php")
    assert r["verdict"] == "suspicious" and len(r["reasons"]) == 3
    c.feedback(r["scan_id"], "correct")
    assert c.history()[0]["user_feedback"] == "correct"
    assert c.stats()["model"]["version"] == "pg-test"


def test_errors_close_the_connection(server):
    with pytest.raises(ServerError, match="bad_key"):
        client(server, "wrong").scan("http://a.com")
    with pytest.raises(ServerError, match="unknown_cmd"):
        client(server).send({"cmd": "shutdown"})
    with pytest.raises(ServerError, match="bad_url"):
        client(server).scan("http://a.com/" + "a" * 3000)
    with pytest.raises(ServerError, match="too_large"):
        client(server).scan("a" * 70_000)


def test_bad_json(server):
    cfg, port = server
    ctx = ssl.create_default_context(cafile=str(cfg.CERT))
    raw = socket.create_connection(("127.0.0.1", port))
    with ctx.wrap_socket(raw, server_hostname="127.0.0.1") as s:
        s.sendall(b"{oops\n")
        assert json.loads(s.makefile().readline())["error"] == "bad_json"


def test_deploy(server, small_bundle):
    cfg, _ = server
    files = small_bundle.to_files()
    with pytest.raises(ServerError, match="bad_key"):
        client(server).deploy(files, "liraz-key-123")
    bad = dict(files, **{"features.json": json.dumps(["x"] * 18)})
    with pytest.raises(ServerError, match="bad_bundle"):
        client(server).deploy(bad, ADMIN)
    assert client(server).deploy(files, ADMIN)["version"] == "pg-test"
    cfg.DEPLOY_FROM = ["10.0.0.5"]                      # now the training station is another computer
    with pytest.raises(ServerError, match="only from the training station"):
        client(server).deploy(files, ADMIN)
    cfg.DEPLOY_FROM = ["127.0.0.1"]


def test_keys_are_stored_only_as_sha256():
    db = Database.get(":memory:")
    KeyRepository(db).add("liraz", key_hash("liraz-key-123"), "client")
    row = db.read("SELECT * FROM access_keys")[0]
    assert "liraz-key-123" not in row.values() and KeyRepository(db).role_of(key_hash("liraz-key-123")) == "client"
    assert KeyRepository(db).role_of(key_hash("guess")) is None


def test_a_quiet_connection_is_opened_again(server):
    c = client(server)
    server[0].TIMEOUT = 1                # the server now closes a connection after 1 quiet second
    try:
        c.history()
        time.sleep(1.5)
        assert c.history() is not None     # a new connection, by itself
    finally:
        server[0].TIMEOUT = config.TIMEOUT
