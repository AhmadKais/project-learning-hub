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
        if not isinstance(msg, dict) or msg.get("cmd") not in list(NEEDS) + ["login"]:
            return error("bad_request", "unknown command")
        if msg["cmd"] == "login":
            return self.login(msg, session)
        who = self.auth.who(msg.get("token"))
        if who is None:
            return error("unauthorized", "log in again")
        if NEEDS[msg["cmd"]] == "admin" and who[1] != "admin":
            return error("unauthorized", "admins only")
        if self.predictor is None and msg["cmd"] != "deploy":
            return error("no_model", "no model on the server yet")
        try:
            return {"ok": True, **getattr(self, msg["cmd"])(msg, who[0])}
        except (BadField, UnknownTeam, ValueError, BundleError) as e:
            return error("bad_field", str(e))

    def login(self, msg, session):
        token, role = self.auth.login(str(msg.get("username", "")), str(msg.get("password", "")))
        if token is None:
            reason = "too many failed tries - wait 15 minutes" if role == "locked" else "wrong name or password"
            return error("unauthorized", reason)
        session["role"] = role
        return {"ok": True, "token": token, "role": role}

    def predict(self, msg, user):
        home, away = field(msg, "home", str), field(msg, "away", str)
        if home == away:
            raise BadField("a team cannot play itself")
        answer = self.predictor.predict(home, away, field(msg, "neutral", bool))
        self.predictions.add(user, home, away, msg["neutral"], answer)
        return answer

    def simulate(self, msg, user):
        groups, runs = field(msg, "groups", list), field(msg, "runs", int)
        if not 1 <= runs <= self.cfg.MAX_SIM_RUNS:
            raise BadField(f"runs must be 1..{self.cfg.MAX_SIM_RUNS}")
        check_groups(groups)
        for team in (t for g in groups for t in g):
            self.predictor.check(team)
        sim = TournamentSimulator(lambda h, a: self.predictor.probabilities(h, a, True), groups)
        start = time.time()
        chances = sim.run(runs, self.cfg.SEED)
        return {"chances": [[t, round(c, 4)] for t, c in chances.items()], "seconds": round(time.time() - start, 2)}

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
        new = self.bundle_dir.with_name(f"incoming_{time.time_ns()}")
        model, meta = unpack(new, field(msg, "model", str), field(msg, "meta", str))
        predictor = Predictor(model)
        with self.lock:
            shutil.rmtree(self.bundle_dir, ignore_errors=True)
            new.rename(self.bundle_dir)
            self.predictor, self.meta = predictor, meta
        return {"model_version": predictor.version}
