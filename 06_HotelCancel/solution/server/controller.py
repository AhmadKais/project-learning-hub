"""Turn one request into one answer. No sockets here."""
import re
from pathlib import Path

from ml.bundle import Bundle, BundleError
from ml.explainer import Explainer
from server.fields import check_booking


NAME = re.compile(r"^[A-Za-z0-9_-]{1,40}$")    # a bundle folder inside bundles/, never a path


def error(code, text=""):
    return {"ok": False, "error": code, "message": text}


class BookingController:
    def __init__(self, auth, bookings, bundle_folder=None, bundles_root="bundles"):
        self.auth = auth
        self.bookings = bookings
        self.root = Path(bundle_folder).parent if bundle_folder else Path(bundles_root)
        self.bundle = None
        if bundle_folder:
            self.deploy(bundle_folder)

    def deploy(self, folder):
        # a broken bundle is refused and the old one stays
        try:
            bundle = Bundle.load(folder)
        except (BundleError, KeyError, ValueError) as e:
            return error("bad_request", str(e))
        self.bundle = bundle
        self.explainer = Explainer(bundle.model, bundle.encoder)
        return {"ok": True, "version": str(folder)}

    def handle(self, msg, session):
        if not isinstance(msg, dict) or "cmd" not in msg:
            return error("bad_request", "missing cmd")
        cmd = msg["cmd"]
        if cmd == "login":
            return self.login(msg, session)
        if "user" not in session:
            return error("unauthorized", "log in first")
        if cmd == "booking":
            return self.booking(msg, session)
        if cmd == "date":
            return self.date(msg)
        if cmd == "deploy":
            if session["user"]["role"] != "admin":
                return error("unauthorized", "admin only")
            name = str(msg.get("folder", ""))
            if not NAME.match(name):
                return error("invalid_field", "folder is a bundle name inside bundles/, like v2")
            return self.deploy(self.root / name)
        return error("bad_request", f"unknown cmd {cmd}")

    def login(self, msg, session):
        user = self.auth.login(str(msg.get("name", "")), str(msg.get("password", "")))
        if user is None:
            return error("unauthorized", "wrong name or password, or locked")
        session["user"] = dict(user)
        return {"ok": True, "role": user["role"]}

    def booking(self, msg, session):
        if self.bundle is None:
            return error("no_model", "no model is deployed")
        try:
            b = check_booking(msg)
        except ValueError as e:
            return error("invalid_field", str(e))
        x = self.bundle.encoder.transform(b)
        p = float(self.bundle.model.predict_proba(x)[0])
        self.bookings.add(b, round(p, 3), session["user"]["id"])
        return {"ok": True, "cancel_prob": round(p, 3), "reasons": self.explainer.reasons(b),
                "flag": p >= self.bundle.threshold}

    def date(self, msg):
        day = str(msg.get("day", ""))[:10]
        count, expected = self.bookings.forecast(day)
        return {"ok": True, "day": day, "count": count, "expected": round(expected, 1),
                "bookings": self.bookings.by_date(day)}
