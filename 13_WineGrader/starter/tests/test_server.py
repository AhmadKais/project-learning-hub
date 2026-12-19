import json
import shutil
import socket
import ssl
import threading
import time

import pytest

from controllers.grade_client import GradeClient
from data_access.db import Database
from data_access.server_repository import ServerRepository
from ml.errors import WineGraderError
from server.controller import ServerController
from server.grade_server import GradeServer
from server.keys import key_hash
from make_cert import make_cert
from tests.conftest import real_wine

pytestmark = pytest.mark.skipif(shutil.which("openssl") is None, reason="openssl needed")


@pytest.fixture(scope="module")
def cert(tmp_path_factory):
    folder = tmp_path_factory.mktemp("cert")
    make_cert(folder / "c.pem", folder / "k.pem")
    return folder / "c.pem"


@pytest.fixture
def server(cfg, bundle_dir, cert):
    shutil.copytree(bundle_dir, cfg.SERVER_BUNDLE)
    repo = ServerRepository(Database(":memory:"))
    repo.add_key("lab1", key_hash("lab-key"), "lab")
    repo.add_key("boss", key_hash("admin-key"), "admin")
    cfg.CERT, cfg.KEY, cfg.MAX_PER_SECOND = cert, cert.with_name("k.pem"), 1000
    s = GradeServer(ServerController(repo, cfg, cfg.SERVER_BUNDLE), cfg, port=0)
    s.start()
    threading.Thread(target=s.serve_forever, daemon=True).start()
    yield s
    s.close()


def client(server, key):
    return GradeClient("127.0.0.1", server.port, server.cfg.CERT, key)


def test_grade_and_history(server):
    c = client(server, "lab-key")
    assert c.grade(real_wine(alcohol=13.5))["grade"] == "high"
    assert len(c.history()) == 1 and c.model_info()["k"] == 5


def test_wrong_key_and_wrong_role(server, bundle_dir):
    with pytest.raises(WineGraderError, match="unknown access key"):
        client(server, "guess").grade(real_wine())
    with pytest.raises(WineGraderError, match="admin"):
        client(server, "lab-key").deploy(bundle_dir)


def test_bad_bundle_refused_old_model_stays(server, bundle_dir):
    model = json.loads((bundle_dir / "model.json").read_text())
    model["weights"] = [0] * 12
    (bundle_dir / "model.json").write_text(json.dumps(model))
    admin = client(server, "admin-key")
    with pytest.raises(WineGraderError, match="old model stays"):
        admin.deploy(bundle_dir)
    assert admin.grade(real_wine(alcohol=13.5))["grade"] == "high"


def test_deploy_works(server, bundle_dir):
    assert client(server, "admin-key").deploy(bundle_dir)["model_version"].startswith("wg-1.0-")


def test_not_json_and_no_tls(server):
    ctx = ssl.create_default_context(cafile=str(server.cfg.CERT))
    with ctx.wrap_socket(socket.create_connection(("127.0.0.1", server.port)), server_hostname="127.0.0.1") as s:
        s.sendall(b"hello\n")
        assert json.loads(s.makefile("rb").readline())["error"] == "bad_request"
    with socket.create_connection(("127.0.0.1", server.port)) as s:     # plain TCP: no answer at all
        s.sendall(b'{"cmd": "grade"}\n')
        s.settimeout(3)
        try:
            answer = s.recv(100)
        except ConnectionResetError:
            answer = b""
        assert b"status" not in answer


def test_rate_limit(server):
    server.cfg.MAX_PER_SECOND = 3
    c = client(server, "lab-key")
    with pytest.raises(WineGraderError, match="too many"):
        for _ in range(10):
            c.model_info()


def test_deploy_only_from_the_training_station(cfg, bundle_dir):
    repo = ServerRepository(Database(":memory:"))
    repo.add_key("boss", key_hash("k"), "admin")
    ctl = ServerController(repo, cfg, cfg.SERVER_BUNDLE)
    reply = ctl.handle({"cmd": "deploy", "key": "k", "files": {}}, peer="10.0.0.9")
    assert reply["error"] == "forbidden"
    assert ctl.handle({"cmd": "grade", "key": "k", "wine": real_wine()})["error"] == "no_model"


def test_a_quiet_connection_is_opened_again(server):
    c = client(server, "lab-key")
    old, server.cfg.TIMEOUT = server.cfg.TIMEOUT, 1     # now it closes a connection after 1 quiet second
    try:
        c.model_info()
        time.sleep(1.5)
        assert c.model_info() is not None     # a new connection, by itself
    finally:
        server.cfg.TIMEOUT = old
