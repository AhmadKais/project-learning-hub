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
        role = self.keys.role_of(key_hash(key))      # the sha256 is looked up, the key is never stored
        if role is None:
            raise CommandError("bad_key", "unknown access key")
        if cmd == "deploy" and role != "admin":
            raise CommandError("bad_key", "deploy needs the admin key")
        if cmd == "deploy" and peer not in self.cfg.DEPLOY_FROM:
            raise CommandError("bad_key", "deploy is accepted only from the training station")

    def handle(self, msg, peer="127.0.0.1"):
        if not isinstance(msg, dict) or not isinstance(msg.get("cmd"), str):
            raise CommandError("bad_request", "a JSON object with cmd is needed")
        if msg["cmd"] not in self.table:
            raise CommandError("unknown_cmd", msg["cmd"][:30])
        self.check_key(msg.get("key", ""), msg["cmd"], peer)
        return dict(status="ok", **self.table[msg["cmd"]](msg))

    def scan(self, msg):
        with self.lock:
            predictor = self.predictor
        if predictor is None:
            raise CommandError("no_model", "no model is loaded")
        try:
            result = predictor.scan(msg.get("url"))
        except PhishGuardError as e:
            raise CommandError("bad_url", str(e))
        scan_id = self.scans.add(result)
        out = asdict(result)
        del out["raw_values"], out["contributions"]
        return dict(out, scan_id=scan_id, sentence=sentence(result.verdict, result.reasons))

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
        files = msg.get("files")
        if not isinstance(files, dict) or not all(isinstance(v, str) for v in files.values()):
            raise CommandError("bad_request", "files must be {name: text}")
        try:
            bundle = Bundle.from_files(files, self.cfg.CODE_VERSION)
        except (BundleError, KeyError, ValueError) as e:
            raise CommandError("bad_bundle", str(e))  # the old model stays
        bundle.save(self.cfg.BUNDLE_DIR)
        new = Predictor(bundle)
        with self.lock:
            self.predictor = new
        return {"version": bundle.meta["version"]}
