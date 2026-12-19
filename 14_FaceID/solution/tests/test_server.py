import json
import shutil
import socket
import ssl
import threading
import types

import numpy as np
import pytest

import config
from conftest import FakeCropper, make_faces
from controllers.id_client import IdClient, ServerError
from data_access.db import Database
from data_access.repositories import RequestRepository, UserRepository
from make_cert import make_cert
from ml.bundle import sha256
from ml.cropper import normalise, to_jpeg
from ml.pipeline import train_final
from server.auth import hash_password
from server.controller import IdController
from server.id_server import IdServer

pytestmark = pytest.mark.skipif(shutil.which("openssl") is None, reason="openssl needed")


@pytest.fixture(scope="module")
def server(tmp_path_factory):
    tmp = tmp_path_factory.mktemp("srv")
    cfg = types.SimpleNamespace(**{k: getattr(config, k) for k in dir(config) if k.isupper()})
    cfg.CERT, cfg.KEY, cfg.EPOCHS, cfg.STRANGERS_VAL, cfg.STRANGERS_TEST = tmp / "c.pem", tmp / "k.pem", 200, 2, 2
    make_cert(cfg.CERT, cfg.KEY)
    images, names = make_faces()
    bundle = train_final(np.array([normalise(i) for i in images]), names, cfg, 10, 0.1, 0.001)[0]
    bundle.save(tmp / "ready")
    db = Database(":memory:")
    users = UserRepository(db)
    users.add("op", *hash_password("op-pass"), "operator")
    users.add("admin", *hash_password("admin-pass"), "admin")
    controller = IdController(users, RequestRepository(db), tmp / "server", FakeCropper())
    srv = IdServer(controller, cfg, port=0)
    srv.start()
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    yield types.SimpleNamespace(cfg=cfg, port=srv.port, tmp=tmp, db=db, images=images, names=names)
    srv.close()


def client(s, name=None, password=None):
    c = IdClient("127.0.0.1", s.port, s.cfg.CERT)
    if name:
        c.login(name, password)
    return c


def test_1_no_model_before_deploy_and_operator_cannot_deploy(server):
    c = client(server, "op", "op-pass")
    with pytest.raises(ServerError, match="no_model"):
        c.identify(to_jpeg(server.images[0].ravel() / 255))
    with pytest.raises(ServerError, match="admin"):
        c.deploy(server.tmp / "ready")


def test_2_a_changed_bundle_is_refused(server):
    bad = server.tmp / "bad"
    shutil.copytree(server.tmp / "ready", bad)
    (bad / "thresholds.json").write_text(json.dumps({"t_face": 1, "t_prob": 0, "names": []}))
    with pytest.raises(ServerError, match="bad_bundle"):
        client(server, "admin", "admin-pass").deploy(bad)


def test_3_deploy_then_identify(server):
    assert client(server, "admin", "admin-pass").deploy(server.tmp / "ready")["version"] == "fid-1.0"
    c = client(server, "op", "op-pass")
    answer = c.identify(to_jpeg(server.images[3].ravel() / 255))
    assert answer["result"] == server.names[3] and answer["recon"].shape == (64, 64)
    assert c.model()["people"] == 8
    rows = server.db.read("SELECT * FROM requests")
    assert rows[-1]["result"] == server.names[3] and "image" not in rows[-1]


def test_4_wrong_password_and_no_login(server):
    with pytest.raises(ServerError, match="unauthorized"):
        client(server, "op", "wrong")
    with pytest.raises(ServerError, match="log in first"):
        client(server).model()


def test_5_bad_images(server):
    c = client(server, "op", "op-pass")
    with pytest.raises(ServerError, match="JPEG"):
        c.identify(b"GIF89a this is not a jpeg")
    with pytest.raises(ServerError, match="bad_image"):
        c.send({"cmd": "identify", "image": "!!! not base64 !!!"})


def test_6_a_huge_line_is_refused(server):
    ctx = ssl.create_default_context(cafile=str(server.cfg.CERT))
    with ctx.wrap_socket(socket.create_connection(("127.0.0.1", server.port)), server_hostname="127.0.0.1") as s:
        s.sendall(b"x" * (server.cfg.MAX_LINE + 10) + b"\n")
        assert json.loads(s.makefile("rb").readline())["error"] == "too_large"


def test_7_a_bundle_without_an_array_is_refused_with_an_answer(server):
    from ml.bundle import sha256
    old = server.tmp / "old"
    shutil.copytree(server.tmp / "ready", old)
    np.savez(old / "W.npz", W=np.zeros((10, 8)))  # no b, no scale
    meta = json.loads((old / "meta.json").read_text())
    meta["sha256"]["W.npz"] = sha256(old / "W.npz")
    (old / "meta.json").write_text(json.dumps(meta))
    with pytest.raises(ServerError, match="bad_bundle"):
        client(server, "admin", "admin-pass").deploy(old)


def test_8_only_bundle_files_can_be_sent(server):
    c = client(server, "admin", "admin-pass")
    with pytest.raises(ServerError, match="unexpected file"):
        c.send({"cmd": "deploy", "files": {"../../evil.py": "cHJpbnQoMSk="}})
