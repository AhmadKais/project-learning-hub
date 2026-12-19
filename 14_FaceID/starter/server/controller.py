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
        raise NotImplementedError("stage 6b")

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
        raise NotImplementedError("stage 6b")

    def model(self):
        if self.identifier is None:
            return error("no_model", "no model is deployed yet")
        b = self.identifier.bundle
        info = {k: b.meta.get(k) for k in ("version", "k", "people", "val_acc", "test_acc", "created_at")}
        return dict(info, ok=True, t_face=b.rule.t_face, t_prob=b.rule.t_prob,
                    days=self.requests.results_by_day()[:7])

    def deploy(self, msg):
        """Write the files to a new folder, check them, and only then switch."""
        raise NotImplementedError("stage 6b")
