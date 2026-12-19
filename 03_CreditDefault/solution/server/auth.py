"""Passwords with bcrypt, the lock after 5 failed tries, and login tokens."""
import secrets
import threading
import time

import bcrypt


def hash_password(password):
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode()


DUMMY = hash_password("dummy")


class Auth:
    def __init__(self, users, cfg, clock=time.time):
        self.users, self.cfg, self.clock = users, cfg, clock
        self.tokens = {}            # token -> (username, role, expires)
        self.lock = threading.Lock()

    def locked(self, username):
        since = self.clock() - self.cfg.LOCK_MINUTES * 60
        return self.users.fails_since(username, since) >= self.cfg.MAX_FAILS

    def login(self, username, password):
        """Return (token, role), or (None, "locked") / (None, "wrong")."""
        if self.locked(username):
            return None, "locked"
        user = self.users.find(username)
        stored = user["pw_hash"] if user else DUMMY          # the same work for an unknown name
        ok = bcrypt.checkpw(password.encode("utf-8"), stored.encode()) and user is not None
        self.users.log_attempt(username, ok, self.clock())   # every try is written down
        if not ok:
            return None, "wrong"
        token = secrets.token_urlsafe(24)
        with self.lock:
            self.tokens[token] = (username, user["role"], self.clock() + self.cfg.TOKEN_MINUTES * 60)
        return token, user["role"]

    def who(self, token):
        """(username, role) for a valid token, else None. An old token is removed."""
        with self.lock:
            entry = self.tokens.get(token) if isinstance(token, str) else None
            if entry and entry[2] < self.clock():
                del self.tokens[token]
                entry = None
        return entry[:2] if entry else None
