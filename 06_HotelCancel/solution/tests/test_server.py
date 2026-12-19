import json
import socket
import ssl
import threading
import time

import pytest

import config
from controllers.reservations_controller import ReservationsController, ServerError
from data_access.db import connect
from data_access.repositories import BookingRepository, UserRepository
from ml.pipeline import train_run
from server.auth import Auth, hash_password
from server.controller import BookingController
from server.make_cert import make_cert
from server.server import BookingServer


@pytest.fixture(scope="module")
def server(tmp_path_factory):
    tmp = tmp_path_factory.mktemp("srv")
    bundle, _ = train_run(config.SAMPLE_CSV, "logistic", epochs=3)
    bundle.save(tmp / "v1")
    make_cert(tmp / "cert.pem", tmp / "key.pem")
    con = connect(tmp / "t.db")
    users = UserRepository(con)
    users.add("dana", hash_password("secret123"))
    users.add("boss", hash_password("boss123"), "admin")
    ctrl = BookingController(Auth(users), BookingRepository(con), tmp / "v1")
    srv = BookingServer(ctrl, "127.0.0.1", 0, tmp / "cert.pem", tmp / "key.pem", timeout=2)
    srv.start()
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    yield srv, tmp
    srv.close()


def client(server):
    srv, tmp = server
    return ReservationsController("127.0.0.1", srv.port, tmp / "cert.pem")


def test_login_score_and_date(server, booking):
    c = client(server)
    with pytest.raises(ServerError, match="unauthorized"):
        c.score(booking)
    c.login("dana", "secret123")
    reply = c.score(booking)
    assert 0 <= reply["cancel_prob"] <= 1 and len(reply["reasons"]) <= 3
    day = c.day("2017-07-15")
    assert day["count"] >= 1 and day["bookings"][0]["ref"] == "B-1"
    c.close()


def test_a_quiet_connection_is_opened_again(server, booking):
    c = client(server)
    c.login("dana", "secret123")
    time.sleep(2.5)                     # the test server closes a connection after 2 quiet seconds
    assert 0 <= c.score(booking)["cancel_prob"] <= 1    # a new connection, logged in again
    c.close()


def test_bad_inputs(server, booking):
    c = client(server)
    c.login("dana", "secret123")
    with pytest.raises(ServerError, match="invalid_field"):
        c.score(dict(booking, reservation_status="Canceled"))
    with pytest.raises(ServerError, match="bad_request"):
        c.send({"cmd": "fly"})
    with pytest.raises(ServerError, match="unauthorized"):
        c.send({"cmd": "deploy", "folder": "x"})
    c.close()


def test_too_large_line(server):
    c = client(server)
    c.connect()
    c.conn.sendall(b"{" + b" " * 9000 + b"}\n")
    reply = json.loads(c.file.readline())
    assert reply["error"] == "too_large"
    c.close()


def test_admin_deploy_bad_bundle_keeps_old(server, booking):
    srv, tmp = server
    c = client(server)
    c.login("boss", "boss123")
    with pytest.raises(ServerError, match="bad_request"):
        c.send({"cmd": "deploy", "folder": "missing"})
    for path in (str(tmp / "v1"), "../v1", "/etc"):          # a name inside bundles/, never a path
        with pytest.raises(ServerError, match="invalid_field"):
            c.send({"cmd": "deploy", "folder": path})
    assert c.send({"cmd": "deploy", "folder": "v1"})["ok"]
    assert "cancel_prob" in c.score(booking)
    c.close()


def test_a_silent_client_does_not_block_the_others(server, booking):
    srv, _ = server
    silent = socket.create_connection(("127.0.0.1", srv.port))     # connects and says nothing
    c = client(server)
    c.login("dana", "secret123")
    assert "cancel_prob" in c.score(booking)
    c.close()
    silent.close()


def test_plain_tcp_is_refused(server):
    srv, _ = server
    s = socket.create_connection(("127.0.0.1", srv.port), timeout=3)
    s.sendall(b'{"cmd": "login"}\n')
    try:
        assert b"ok" not in s.recv(100)
    except (ConnectionResetError, ssl.SSLError, socket.timeout):
        pass
    s.close()
