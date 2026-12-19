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
        if not isinstance(msg, dict) or msg.get("cmd") not in list(NEEDS) + ["login"]:
            return error("bad_request", "unknown command")
        if msg["cmd"] == "login":
            return self.login(msg, session)
        who = self.auth.who(msg.get("token"))
        if who is None:
            return error("unauthorized", "log in again")
        if NEEDS[msg["cmd"]] == "manager" and who[1] != "manager":
            return error("unauthorized", "managers only")
        if self.service is None and msg["cmd"] in ("score", "model"):
            return error("no_model", "no model on the server yet")
        try:
            return {"ok": True, **getattr(self, msg["cmd"])(msg, who[0])}
        except (BadField, BadCustomer) as e:
            return error("invalid_field", str(e), e.field)
        except BundleError as e:
            return error("invalid_field", str(e), "bundle")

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
        ref = self.ref(msg, required=False)
        answer = self.service.score(msg.get("customer"))
        if ref:
            self.scores.save_many([(ref, answer["risk"], answer["call"], answer["reasons"], answer["model_version"])])
        return answer

    def risk_list(self, msg, user):
        return {"rows": self.scores.risk_list(self.cfg.RISK_LIST_PART), "customers": self.scores.count()}

    def contacted(self, msg, user):
        ref = self.ref(msg, required=True)
        if self.scores.find(ref) is None:
            raise BadField(f"no customer {ref}", "customer_ref")
        return {"marked": self.scores.mark_contacted(ref, user)}

    def export(self, msg, user):
        rows = self.scores.risk_list(self.cfg.RISK_LIST_PART)
        self.users.log_export(user, len(rows))          # every export is written down
        return {"rows": rows}

    def model(self, msg, user):
        return {"model_version": self.service.version, "main": self.service.main,
                "threshold": self.service.threshold, "results": self.meta.get("results", {}),
                "created": self.meta.get("created")}

    def deploy(self, msg, user):
        new = self.bundle_dir.with_name(f"incoming_{time.time_ns()}")
        model, meta = unpack(new, str(msg.get("model", "")), str(msg.get("meta", "")))
        service = ScoringService(model, self.cfg)
        with self.lock:
            shutil.rmtree(self.bundle_dir, ignore_errors=True)
            new.rename(self.bundle_dir)
            self.service, self.meta = service, meta
        return {"model_version": service.version}
