"""The server commands (Command pattern): one function per cmd, one JSON dict in and out."""
import hmac
import threading
from dataclasses import asdict

from model.bundle import BundleError, ModelBundle
from model.email_parser import parse
from model.spam_filter import SpamFilter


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
    def __init__(self, holder, scans, feedback, cfg, tokenizer):
        self.holder = holder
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
        key = str(key)
        admin = hmac.compare_digest(key, self.cfg["admin_key"])
        client = any(hmac.compare_digest(key, k) for k in self.cfg["client_keys"])
        if cmd in self.admin_only and not admin:
            raise ProtocolError("bad_key", "admin key needed")
        if not (admin or client):
            raise ProtocolError("bad_key", "unknown access key")

    def handle(self, msg):
        if not isinstance(msg, dict) or not isinstance(msg.get("cmd"), str):
            raise ProtocolError("bad_request", "a JSON object with cmd is needed")
        if msg["cmd"] not in self.table:
            raise ProtocolError("unknown_cmd", msg["cmd"][:30])
        self.check_key(msg.get("key", ""), msg["cmd"])
        return dict(status="ok", **self.table[msg["cmd"]](msg))

    def classify(self, msg):
        text = msg.get("text")
        if not isinstance(text, str) or not text.strip():
            raise ProtocolError("bad_request", "text is missing")
        if len(text) > self.cfg["max_text"]:
            raise ProtocolError("too_large", "text is over 100,000 characters")
        spam_filter = self.holder.get()
        if spam_filter is None:
            raise ProtocolError("no_model", "no bundle is loaded")
        v = spam_filter.check(text)
        scan_id = self.scans.add(parse(text).subject, text, v)
        alert = self.feedback_repo.error_rate_last_week(self.scans) > 0.05
        return dict(asdict(v), scan_id=scan_id, alert=alert)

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
        files = msg.get("files")
        if not isinstance(files, dict) or not all(isinstance(v, str) for v in files.values()):
            raise ProtocolError("bad_request", "files must be {name: text}")
        try:
            bundle = ModelBundle.from_files(files, self.tokenizer)
        except (BundleError, KeyError, ValueError) as e:
            raise ProtocolError("bad_bundle", str(e))  # the old bundle stays
        bundle.save(self.bundle_dir)
        self.holder.swap(bundle)
        ids = [i for i in msg.get("feedback_ids", []) if isinstance(i, int)]
        self.feedback_repo.mark_used(ids)
        return {"version": bundle.version}

    def feedback_export(self, msg):
        return {"feedback": self.feedback_repo.pending()}
