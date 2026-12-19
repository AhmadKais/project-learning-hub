"""Every command of the protocol. Each one gets a dict and returns a dict."""
import shutil
import threading
import time
from pathlib import Path

from ml.bundle import BundleError, load_bundle, save_ratings, unpack
from ml.predictor import Predictor, UnknownTeam
from ml.simulator import TournamentSimulator, check_groups

NEEDS = {"predict": "journalist", "simulate": "journalist", "ratings": "journalist", "history": "journalist",
         "model": "journalist", "deploy": "admin", "result": "admin"}


class BadField(Exception):
    pass


def error(code, message):
    return {"ok": False, "error": code, "message": message}


def field(msg, name, kind):
    value = msg.get(name)
    if not isinstance(value, kind) or (isinstance(value, bool) and kind is not bool):
        raise BadField(f"{name} is missing or has the wrong type")
    return value


class MatchController:
    def __init__(self, auth, predictions, cfg, bundle_dir):
        self.auth, self.predictions, self.cfg = auth, predictions, cfg
        self.bundle_dir = Path(bundle_dir)
        self.lock = threading.Lock()
        self.predictor = self.meta = None
        try:
            model, self.meta = load_bundle(self.bundle_dir)
            self.predictor = Predictor(model)
        except BundleError:
            pass                    # no model yet - deploy one

    def handle(self, msg, session):
        raise NotImplementedError("stage 6b")

    def login(self, msg, session):
        token, role = self.auth.login(str(msg.get("username", "")), str(msg.get("password", "")))
        if token is None:
            reason = "too many failed tries - wait 15 minutes" if role == "locked" else "wrong name or password"
            return error("unauthorized", reason)
        session["role"] = role
        return {"ok": True, "token": token, "role": role}

    def predict(self, msg, user):
        raise NotImplementedError("stage 6b")

    def simulate(self, msg, user):
        raise NotImplementedError("stage 6b")

    def ratings(self, msg, user):
        return {"top": self.predictor.top(400)}

    def history(self, msg, user):
        return {"rows": self.predictions.mine(user)}

    def model(self, msg, user):
        m = self.predictor.model
        return {"model_version": self.predictor.version, "k": m["k"], "h": m["h"], "teams": len(m["ratings"]),
                "results": self.meta.get("results", {}), "created": self.meta.get("created")}

    def result(self, msg, user):
        home, away = field(msg, "home", str), field(msg, "away", str)
        hg, ag = field(msg, "home_goals", int), field(msg, "away_goals", int)
        if not (0 <= hg <= 50 and 0 <= ag <= 50):
            raise BadField("goals must be 0..50")
        with self.lock:
            new = self.predictor.add_result(home, away, hg, ag, field(msg, "neutral", bool))
            save_ratings(self.bundle_dir, self.predictor.model, self.predictor.rater.ratings)
        self.predictions.set_result(home, away, "home" if hg > ag else "draw" if hg == ag else "away")
        return {"ratings": new}

    def deploy(self, msg, user):
        raise NotImplementedError("stage 6b")
