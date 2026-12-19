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
        raise NotImplementedError("stage 7b")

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
        raise NotImplementedError("stage 7b")
