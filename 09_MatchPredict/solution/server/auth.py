"""Passwords (scrypt with a salt), the lock after 5 failed tries, and login tokens."""
import hashlib
import hmac
import os
import secrets
import threading
import time


def hash_password(password, salt=None):
    salt = salt or os.urandom(16).hex()
    digest = hashlib.scrypt(password.encode("utf-8"), salt=bytes.fromhex(salt), n=2 ** 14, r=8, p=1)
    return salt, digest.hex()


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
        if self.locked(username):
            return None, "locked"
        user = self.users.find(username)
        salt, stored = (user["salt"], user["pw_hash"]) if user else self.dummy   # the same work for a wrong name
        ok = hmac.compare_digest(hash_password(password, salt)[1], stored) and user is not None
        self.users.log_attempt(username, ok, self.clock())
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
