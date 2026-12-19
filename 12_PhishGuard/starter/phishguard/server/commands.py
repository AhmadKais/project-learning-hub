"""Every cmd of the protocol is one method (Command pattern)."""
import threading
from dataclasses import asdict

from phishguard.ml.bundle import Bundle, BundleError
from phishguard.ml.explainer import sentence
from phishguard.ml.predictor import Predictor
from phishguard.models import PhishGuardError
from phishguard.server.keys import key_hash


class CommandError(Exception):
    def __init__(self, code, message=""):
        super().__init__(message)
        self.code = code
        self.message = message


class Commands:
    def __init__(self, scans, keys, cfg, predictor=None):
        self.scans = scans
        self.keys = keys
        self.cfg = cfg
        self.predictor = predictor
        self.lock = threading.Lock()  # the bundle is swapped under this lock
        self.table = {"scan": self.scan, "history": self.history, "feedback": self.feedback,
                      "stats": self.stats, "delete_history": self.delete_history,
                      "deploy": self.deploy}

    def check_key(self, key, cmd, peer):
        raise NotImplementedError("stage 7b")

    def handle(self, msg, peer="127.0.0.1"):
        raise NotImplementedError("stage 7b")

    def scan(self, msg):
        raise NotImplementedError("stage 7b")

    def history(self, msg):
        limit = msg.get("limit", 200)
        return {"scans": self.scans.history(limit if isinstance(limit, int) and 0 < limit <= 1000 else 200)}

    def feedback(self, msg):
        if not isinstance(msg.get("scan_id"), int) or msg.get("feedback") not in ("correct", "wrong"):
            raise CommandError("bad_request", "scan_id and feedback (correct / wrong) are needed")
        if not self.scans.set_feedback(msg["scan_id"], msg["feedback"]):
            raise CommandError("bad_request", "no such scan")
        return {}

    def stats(self, msg):
        with self.lock:
            meta = self.predictor.bundle.meta if self.predictor else {}
            threshold = self.predictor.bundle.threshold if self.predictor else None
        return {"daily": self.scans.daily_stats(), "wrong_features": self.scans.wrong_features(),
                "model": {"version": meta.get("version"), "threshold": threshold,
                          "trained_at": meta.get("trained_at"), "val": meta.get("val")}}

    def delete_history(self, msg):
        self.scans.delete_all()
        return {}

    def deploy(self, msg):
        raise NotImplementedError("stage 7b")
