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
        raise NotImplementedError("stage 6a")

    def who(self, token):
        """(username, role) for a valid token, else None. An old token is removed."""
        raise NotImplementedError("stage 6a")
