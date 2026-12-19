"""Every command of the protocol: check the key, check the input, answer with one dict."""
import json
import shutil
import threading
import time
from pathlib import Path

from ml.bundle import Bundle
from ml.errors import BundleError, WineGraderError
from ml.grading import GradingService, check_wine
from server.keys import key_hash

COMMANDS = {"grade": "lab", "history": "lab", "add_wine": "lab", "model_info": "lab",
            "deploy": "admin", "pending": "admin"}


def error(code, message):
    return {"status": "error", "error": code, "message": message}


class ServerController:
    def __init__(self, repo, cfg, bundle_dir):
        self.repo, self.cfg = repo, cfg
        self.bundle_dir = Path(bundle_dir)
        self.lock = threading.Lock()
        self.service = None
        try:
            self.service = GradingService(Bundle.load(self.bundle_dir, cfg.FEATURES), cfg)
        except BundleError:
            pass    # no model yet - deploy one

    def handle(self, msg, peer="127.0.0.1"):
        if not isinstance(msg, dict) or msg.get("cmd") not in COMMANDS:
            return error("bad_request", "unknown command")
        who = self.repo.find_key(key_hash(msg.get("key", "")))
        if who is None:
            return error("bad_key", "unknown access key")
        cmd = msg["cmd"]
        if COMMANDS[cmd] == "admin" and who["role"] != "admin":
            return error("forbidden", "this needs the admin key")
        if cmd == "deploy" and peer not in self.cfg.DEPLOY_FROM:
            return error("forbidden", "deploy only from the training station")
        if self.service is None and cmd in ("grade", "add_wine", "model_info"):
            return error("no_model", "no model on the server - deploy one")
        try:
            return {"status": "ok", **getattr(self, cmd)(msg, who["name"])}
        except WineGraderError as e:
            return error("bad_input", str(e))

    def grade(self, msg, name):
        answer = self.service.grade(msg.get("wine"))
        self.repo.add_grading(name, msg["wine"], answer)    # the wine and the answer, for history
        return answer

    def history(self, msg, name):
        return {"rows": self.repo.history(name)}

    def add_wine(self, msg, name):
        wine = check_wine(msg.get("wine"), self.cfg).tolist()
        quality = msg.get("quality")
        if not isinstance(quality, int) or isinstance(quality, bool) or not 0 <= quality <= 10:
            raise WineGraderError("quality must be a whole number 0..10")
        flagged = self.service.audit(wine, quality)
        wine_id = self.repo.add_pending(name, wine, quality, flagged)
        return {"pending_id": wine_id, "flagged": flagged}

    def model_info(self, msg, name):
        return self.service.info()

    def pending(self, msg, name):
        return {"rows": self.repo.take_pending()}

    def deploy(self, msg, name):
        files = msg.get("files")
        if not isinstance(files, dict) or set(files) != {"train.json", "scaler.json", "model.json", "meta.json"}:
            raise WineGraderError("a bundle is exactly train, scaler, model and meta")
        new = self.bundle_dir.with_name(f"incoming_{time.time_ns()}")
        new.mkdir(parents=True)
        try:
            for fname, text in files.items():
                (new / fname).write_text(str(text), encoding="utf-8")
            service = GradingService(Bundle.load(new, self.cfg.FEATURES), self.cfg)   # checked before use
        except (BundleError, ValueError, KeyError, TypeError, json.JSONDecodeError) as e:
            shutil.rmtree(new, ignore_errors=True)
            raise WineGraderError(f"bundle refused, the old model stays: {e}")
        with self.lock:
            shutil.rmtree(self.bundle_dir, ignore_errors=True)
            new.rename(self.bundle_dir)
            self.service = service
        return {"model_version": service.version}
