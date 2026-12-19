"""The server commands (Command pattern): one function per cmd, one JSON dict in and out."""
import threading
from dataclasses import asdict

from model.bundle import BundleError, ModelBundle
from model.email_parser import parse
from model.spam_filter import SpamFilter
from server.keys import key_hash


class ProtocolError(Exception):
    def __init__(self, code, message=""):
        super().__init__(message)
        self.code = code
        self.message = message


class ModelHolder:
    """The bundle in use. It is swapped under a lock, so a request never sees half a bundle."""

    def __init__(self):
        self.lock = threading.Lock()
        self.filter = None

    def get(self):
        with self.lock:
            return self.filter

    def swap(self, bundle):
        new_filter = SpamFilter(bundle)
        with self.lock:
            self.filter = new_filter


class Commands:
    def __init__(self, holder, scans, feedback, cfg, tokenizer, keys):
        self.holder = holder
        self.keys = keys
        self.scans = scans
        self.feedback_repo = feedback
        self.cfg = cfg["server"]
        self.bundle_dir = cfg["paths"]["bundle"]
        self.tokenizer = tokenizer
        self.table = {"classify": self.classify, "feedback": self.feedback, "history": self.history,
                      "model_info": self.model_info, "deploy": self.deploy,
                      "feedback_export": self.feedback_export}
        self.admin_only = {"deploy", "feedback_export"}

    def check_key(self, key, cmd):
        raise NotImplementedError("stage 7b")

    def handle(self, msg):
        raise NotImplementedError("stage 7b")

    def classify(self, msg):
        raise NotImplementedError("stage 7b")

    def feedback(self, msg):
        scan_id, label = msg.get("scan_id"), msg.get("label")
        if not isinstance(scan_id, int) or label not in ("ham", "spam"):
            raise ProtocolError("bad_request", "scan_id and label (ham/spam) are needed")
        if self.scans.get(scan_id) is None:
            raise ProtocolError("bad_request", "no such scan")
        return {"feedback_id": self.feedback_repo.add(scan_id, label)}

    def history(self, msg):
        limit = msg.get("limit", 100)
        limit = min(limit, 500) if isinstance(limit, int) and limit > 0 else 100
        return {"scans": self.scans.history(limit, msg.get("verdict"))}

    def model_info(self, msg):
        f = self.holder.get()
        if f is None:
            raise ProtocolError("no_model", "no bundle is loaded")
        b = f.bundle
        return {"version": b.version, "main": b.main, "threshold": b.threshold,
                "cv": b.metrics.get("cv", {}), "false_positives": self.feedback_repo.false_positives(),
                "alert": self.feedback_repo.error_rate_last_week(self.scans) > 0.05}

    def deploy(self, msg):
        raise NotImplementedError("stage 7b")

    def feedback_export(self, msg):
        return {"feedback": self.feedback_repo.pending()}
