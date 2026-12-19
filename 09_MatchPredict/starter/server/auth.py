"""Passwords (scrypt with a salt), the lock after 5 failed tries, and login tokens."""
import hashlib
import hmac
import os
import secrets
import threading
import time


def hash_password(password, salt=None):
    raise NotImplementedError("stage 6a")


class Auth:
    def __init__(self, users, cfg, clock=time.time):
        self.users, self.cfg, self.clock = users, cfg, clock
        self.tokens = {}            # token -> (username, role, expires)
        self.lock = threading.Lock()
        self.dummy = hash_password("dummy")

    def locked(self, username):
        since = self.clock() - self.cfg.LOCK_MINUTES * 60
        return self.users.fails_since(username, since) >= self.cfg.MAX_FAILS

    def login(self, username, password):
        """Return (token, role), or (None, reason)."""
        raise NotImplementedError("stage 6a")

    def who(self, token):
        """(username, role) for a valid token, else None. An old token is removed."""
        raise NotImplementedError("stage 6a")
