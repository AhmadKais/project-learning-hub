import json
import shutil
import socket
import ssl
import threading

import pytest

from data_access.db import connect
from data_access.feedback_repo import FeedbackRepository
from data_access.key_repo import KeyRepository
from data_access.scan_repo import ScanRepository
from model.training import train_bundle
from presenter.scan_client import ScanClient, ServerError
from server.keys import key_hash
from server.make_cert import make_cert
from server.protocol import Commands, ModelHolder
from server.socket_server import SocketServer

pytestmark = pytest.mark.skipif(shutil.which("openssl") is None, reason="openssl needed")
ADMIN = "admin-key-only-for-the-tests"


@pytest.fixture(scope="module")
def running(tmp_path_factory):
    import copy

    import config
    from model.tokenizer import Tokenizer, load_stopwords
    tmp = tmp_path_factory.mktemp("srv")
    cfg = copy.deepcopy(config.CFG)
    cfg["features"]["vocab_size"] = 1000
    cfg["models"]["epochs"] = 20
    cfg["paths"]["bundle"] = tmp / "bundle"
    cfg["server"].update(cert=tmp / "c.pem", key=tmp / "k.pem", port=0, requests_per_minute=1000)
    make_cert(cfg["server"]["cert"], cfg["server"]["key"])
    bundle = train_bundle(cfg, cv=False)[0]
    holder = ModelHolder()
    holder.swap(bundle)
    con = connect()
    keys = KeyRepository(con)
    keys.add("dana", key_hash("dana-key-123"), "client")
    keys.add("boss", key_hash(ADMIN), "admin")
    tok = Tokenizer(load_stopwords(cfg["data"]["stopwords"]))
    server = SocketServer(Commands(holder, ScanRepository(con), FeedbackRepository(con), cfg, tok, keys),
                          cfg["server"])
    server.start()
    threading.Thread(target=server.serve_forever, daemon=True).start()
    yield cfg, server.port, bundle
    server.close()


def client(running, key="dana-key-123"):
    cfg, port, _ = running
    return ScanClient("127.0.0.1", port, cfg["server"]["cert"], key)


def test_classify_feedback_history(running):
    c = client(running)
    r = c.classify("URGENT! You have WON a £2000 prize, call 09061701461 now")
    assert r["verdict"] == "spam" and r["scan_id"] > 0
    assert c.feedback(r["scan_id"], "ham")["feedback_id"] > 0
    assert c.history(5)[0]["id"] == r["scan_id"]
    assert c.model_info()["false_positives"] >= 1


def test_keys_are_stored_only_as_sha256():
    con = connect()
    KeyRepository(con).add("dana", key_hash("dana-key-123"), "client")
    row = con.execute("SELECT * FROM access_keys").fetchone()
    assert "dana-key-123" not in tuple(row) and row["key_hash"] == key_hash("dana-key-123")
    assert KeyRepository(con).role_of(key_hash("dana-key-123")) == "client"
    assert KeyRepository(con).role_of(key_hash("guess")) is None


def test_bad_key_and_unknown_cmd(running):
    with pytest.raises(ServerError, match="bad_key"):
        client(running, "wrong").classify("hello")
    with pytest.raises(ServerError, match="unknown_cmd"):
        client(running).send({"cmd": "rm -rf"})
    with pytest.raises(ServerError, match="bad_key"):  # a normal key cannot deploy
        client(running).deploy({}, [], "dana-key-123")


def test_bad_json_and_too_long(running):
    cfg, port, _ = running
    ctx = ssl.create_default_context(cafile=str(cfg["server"]["cert"]))
    raw = socket.create_connection(("127.0.0.1", port))
    with ctx.wrap_socket(raw, server_hostname="127.0.0.1") as s:
        s.sendall(b"{not json\n")
        assert json.loads(s.makefile().readline())["error"] == "bad_json"
    with pytest.raises(ServerError, match="too_large"):
        client(running).classify("a" * 100_001)


def test_deploy_good_and_bad(running):
    cfg, _, bundle = running
    admin = ADMIN
    files = bundle.to_files()
    assert client(running).deploy(files, [], admin)["version"] == bundle.version
    with pytest.raises(ServerError, match="bad_bundle"):
        client(running).deploy(dict(files, **{"version.txt": "evil"}), [], admin)
    assert client(running).model_info()["version"] == bundle.version  # the old one stays


def test_plain_tcp_is_refused(running):
    _, port, _ = running
    with socket.create_connection(("127.0.0.1", port), timeout=5) as s:
        s.sendall(b'{"cmd": "model_info", "key": "dana-key-123"}\n')
        try:
            answer = s.recv(1000)
        except ConnectionResetError:
            answer = b""
        assert b"status" not in answer  # no TLS, no answer
