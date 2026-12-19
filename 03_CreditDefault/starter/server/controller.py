"""Every command of the protocol. Each one gets a dict and returns a dict."""
import re
import shutil
import threading
import time
from pathlib import Path

from ml.bundle import BundleError, load_bundle, unpack
from ml.scorer import BadCustomer, ScoringService

NEEDS = {"score": "agent", "risk_list": "agent", "contacted": "agent", "export": "agent", "model": "agent",
         "deploy": "manager"}
REF = re.compile(r"^C\d{1,8}$")      # an internal customer number - never a name or an ID card


class BadField(Exception):
    def __init__(self, message, field=None):
        super().__init__(message)
        self.field = field


def error(code, message, field=None):
    reply = {"ok": False, "error": code, "message": message}
    if field:
        reply["field"] = field
    return reply


class CreditController:
    def __init__(self, auth, scores, users, cfg, bundle_dir):
        self.auth, self.scores, self.users, self.cfg = auth, scores, users, cfg
        self.bundle_dir = Path(bundle_dir)
        self.lock = threading.Lock()
        self.service = self.meta = None
        try:
            model, self.meta = load_bundle(self.bundle_dir)
            self.service = ScoringService(model, cfg)
        except BundleError:
            pass                    # no model yet - a manager deploys one

    def handle(self, msg, session):
        raise NotImplementedError("stage 6b")

    def login(self, msg, session):
        token, role = self.auth.login(str(msg.get("username", "")), str(msg.get("password", "")))
        if token is None:
            reason = "too many failed tries - wait 15 minutes" if role == "locked" else "wrong name or password"
            return error("unauthorized", reason)
        session["role"] = role
        return {"ok": True, "token": token, "role": role}

    def ref(self, msg, required):
        ref = msg.get("customer_ref")
        if ref is None and not required:
            return None
        if not isinstance(ref, str) or not REF.match(ref):
            raise BadField("customer_ref is C and a number, like C00042", "customer_ref")
        return ref

    def score(self, msg, user):
        raise NotImplementedError("stage 6b")

    def risk_list(self, msg, user):
        return {"rows": self.scores.risk_list(self.cfg.RISK_LIST_PART), "customers": self.scores.count()}

    def contacted(self, msg, user):
        raise NotImplementedError("stage 6b")

    def export(self, msg, user):
        rows = self.scores.risk_list(self.cfg.RISK_LIST_PART)
        self.users.log_export(user, len(rows))          # every export is written down
        return {"rows": rows}

    def model(self, msg, user):
        return {"model_version": self.service.version, "main": self.service.main,
                "threshold": self.service.threshold, "results": self.meta.get("results", {}),
                "created": self.meta.get("created")}

    def deploy(self, msg, user):
        raise NotImplementedError("stage 6b")
