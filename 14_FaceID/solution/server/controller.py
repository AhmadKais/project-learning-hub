"""Turn one request into one answer. No sockets here - the server only moves the lines."""
import base64
import binascii
import shutil
import threading
import time
from pathlib import Path

from ml.bundle import Bundle, BundleError
from ml.cropper import ImageError
from ml.identifier import Identifier
from server.auth import check_password


def error(code, message=""):
    return {"ok": False, "error": code, "message": message}


class IdController:
    def __init__(self, users, requests, bundle_dir, cropper=None, max_fails=5, lock_minutes=15):
        self.users = users
        self.max_fails, self.lock_minutes = max_fails, lock_minutes
        self.cropper = cropper
        self.requests = requests
        self.bundle_dir = Path(bundle_dir)
        self.lock = threading.Lock()
        self.identifier = None
        if (self.bundle_dir / "meta.json").exists():
            self.identifier = Identifier(Bundle.load(self.bundle_dir), self.cropper)

    def handle(self, msg, session):
        if not isinstance(msg, dict) or not isinstance(msg.get("cmd"), str):
            return error("bad_request", "missing cmd")
        cmd = msg["cmd"]
        if cmd == "login":
            return self.login(msg, session)
        if "user" not in session:
            return error("unauthorized", "log in first")
        if cmd == "identify":
            return self.identify(msg, session)
        if cmd == "model":
            return self.model()
        if cmd == "deploy":
            if session["user"]["role"] != "admin":
                return error("unauthorized", "only an admin can deploy")
            return self.deploy(msg)
        return error("bad_request", f"unknown cmd {cmd}")

    def login(self, msg, session):
        name = str(msg.get("name", ""))
        if self.users.fails_since(name, time.time() - self.lock_minutes * 60) >= self.max_fails:
            return error("unauthorized", f"too many failed tries - wait {self.lock_minutes} minutes")
        user = self.users.get(name)
        ok = check_password(user, str(msg.get("password", "")))
        self.users.log_attempt(name, ok, time.time())
        if not ok:
            return error("unauthorized", "wrong name or password")
        session["user"] = {"name": user["name"], "role": user["role"]}
        return {"ok": True, "role": user["role"]}

    def identify(self, msg, session):
        identifier = self.identifier
        if identifier is None:
            return error("no_model", "no model is deployed yet")
        try:
            data = base64.b64decode(str(msg.get("image", "")), validate=True)
            answer = identifier.identify_jpeg(data)
        except (binascii.Error, ImageError) as e:
            return error("bad_image", str(e))
        version = identifier.bundle.meta["version"]
        self.requests.add(session["user"]["name"], answer["result"], answer["confidence"],
                          answer.get("recon_error"), version)  # the result only, never the image
        if "recon" in answer:
            answer["recon"] = base64.b64encode(answer["recon"].tobytes()).decode()
        return dict(answer, ok=True, model_version=version)

    def model(self):
        if self.identifier is None:
            return error("no_model", "no model is deployed yet")
        b = self.identifier.bundle
        info = {k: b.meta.get(k) for k in ("version", "k", "people", "val_acc", "test_acc", "created_at")}
        return dict(info, ok=True, t_face=b.rule.t_face, t_prob=b.rule.t_prob,
                    days=self.requests.results_by_day()[:7])

    def deploy(self, msg):
        """Write the files to a new folder, check them, and only then switch."""
        files = msg.get("files")
        if not isinstance(files, dict):
            return error("bad_request", "files missing")
        new = self.bundle_dir.with_name(f"incoming_{time.time_ns()}")
        try:
            new.mkdir(parents=True)
            for name, text in files.items():
                if name not in ("mean.npy", "faces.npy", "W.npz", "thresholds.json", "meta.json"):
                    raise BundleError(f"unexpected file {name}")
                (new / name).write_bytes(base64.b64decode(text, validate=True))
            identifier = Identifier(Bundle.load(new), self.cropper)
        except (BundleError, binascii.Error, KeyError, ValueError, OSError) as e:
            shutil.rmtree(new, ignore_errors=True)
            return error("bad_bundle", str(e))  # the old model stays
        with self.lock:
            shutil.rmtree(self.bundle_dir, ignore_errors=True)
            new.rename(self.bundle_dir)
            self.identifier = Identifier(Bundle.load(self.bundle_dir), self.cropper)
        return {"ok": True, "version": identifier.bundle.meta["version"]}
