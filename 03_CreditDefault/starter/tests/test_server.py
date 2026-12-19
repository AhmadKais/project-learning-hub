import shutil
import socket
import threading
import time

import pytest

from controllers.credit_client import CreditClient, ServerError
from data_access.db import Database
from data_access.repositories import ScoreRepository, UserRepository
from server.auth import Auth, hash_password
from server.controller import CreditController
from server.credit_server import CreditServer
from tests.conftest import customer

pytestmark = pytest.mark.skipif(shutil.which("openssl") is None, reason="openssl needed")


def start_server(cfg, cert, bundle_dir=None):
    if bundle_dir:
        shutil.copytree(bundle_dir, cfg.SERVER_BUNDLE)
    db = Database(":memory:")
    users = UserRepository(db)
    users.add("dana", hash_password("goodpass1"), "agent")
    users.add("boss", hash_password("bosspass1"), "manager")
    cfg.CERT, cfg.KEY, cfg.MAX_PER_SECOND = cert, cert.with_name("k.pem"), 1000
    s = CreditServer(CreditController(Auth(users, cfg), ScoreRepository(db), users, cfg, cfg.SERVER_BUNDLE), cfg, 0)
    s.start()
    threading.Thread(target=s.serve_forever, daemon=True).start()
    return s


@pytest.fixture
def server(cfg, cert, bundle_dir):
    s = start_server(cfg, cert, bundle_dir)
    yield s
    s.close()


def login(server, name="dana", password="goodpass1"):
    c = CreditClient("127.0.0.1", server.port, server.cfg.CERT)
    c.login(name, password)
    return c


def test_end_to_end(server, bundle_dir):
    """Deploy, score two customers, the risk list, mark one as called, export - all through the server."""
    boss = login(server, "boss", "bosspass1")
    assert boss.deploy(bundle_dir)["model_version"] .startswith("cd-1.0-")
    c = login(server)
    late = c.score(customer(PAY_0=3, PAY_2=3), "C00007")
    c.score(customer(PAY_0=-1, PAY_2=-1, PAY_3=-1), "C00008")
    assert late["call"] and len(late["reasons"]) == 3
    rows = c.risk_list()["rows"]
    assert rows[0]["customer_ref"] == "C00007"
    assert c.contacted("C00007") and not login(server, "boss", "bosspass1").contacted("C00007")
    assert c.export()[0]["contacted_by"] == "dana"
    assert server.controller.users.exports()[0]["username"] == "dana"


def test_manager_may_send_a_big_bundle(server, bundle_dir, tmp_path):
    big = shutil.copytree(bundle_dir, tmp_path / "big")
    meta = big / "meta.json"
    meta.write_text(meta.read_text(encoding="utf-8")[:-1] + ', "notes": "' + "x" * 20000 + '"}', encoding="utf-8")
    assert login(server, "boss", "bosspass1").deploy(big)["model_version"] .startswith("cd-1.0-")


def test_server_input(server):
    c = login(server)
    for call, field in [(lambda: c.score(customer(AGE=150)), "AGE"), (lambda: c.score({"LIMIT_BAL": 1}), "SEX"),
                        (lambda: c.score(customer(), "Dana Cohen"), "customer_ref"),
                        (lambda: c.contacted("C99999"), "customer_ref")]:
        with pytest.raises(ServerError) as e:
            call()
        assert e.value.code == "invalid_field" and e.value.field == field
    with pytest.raises(ServerError, match="unknown command"):
        c.send("drop_tables")
    with pytest.raises(ServerError, match="too big"):
        c.score(customer(note="x" * 9000))


def test_login_and_roles(server, bundle_dir):
    with pytest.raises(ServerError, match="wrong"):
        login(server, password="nope")
    with pytest.raises(ServerError, match="log in"):
        CreditClient("127.0.0.1", server.port, server.cfg.CERT).risk_list()
    with pytest.raises(ServerError, match="managers"):
        login(server).deploy(bundle_dir)


def test_bad_bundle_refused_old_model_stays(server, bundle_dir, tmp_path):
    shutil.copytree(bundle_dir, tmp_path / "bad")
    (tmp_path / "bad" / "model.json").write_text("{}", encoding="utf-8")
    with pytest.raises(ServerError, match="refused"):
        login(server, "boss", "bosspass1").deploy(tmp_path / "bad")
    assert login(server).score(customer())["model_version"] .startswith("cd-1.0-")


def test_no_model_yet(cfg, cert):
    with pytest.raises(ServerError) as e:
        login(start_server(cfg, cert)).score(customer())
    assert e.value.code == "no_model"


def test_plain_tcp_gets_nothing(server):
    raw = socket.create_connection(("127.0.0.1", server.port), timeout=5)
    raw.sendall(b'{"cmd": "risk_list"}\n')
    try:
        answer = raw.recv(100)
    except ConnectionResetError:
        answer = b""
    raw.close()
    assert b"rows" not in answer       # no TLS -> no data


def test_reconnects_after_idle_timeout(server):
    server.cfg.TIMEOUT = 0.3
    c = login(server)
    time.sleep(0.6)
    assert "rows" in c.risk_list()
