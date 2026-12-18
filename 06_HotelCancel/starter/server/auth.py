"""Passwords with bcrypt, and a lock after too many wrong tries."""
import time

import bcrypt


def hash_password(password):
    raise NotImplementedError("stage 6a")


DUMMY = bcrypt.hashpw(b"dummy", bcrypt.gensalt()).decode()


class Auth:
    def __init__(self, users, max_fails=5, lock_minutes=15):
        self.users = users
        self.max_fails = max_fails
        self.lock_seconds = lock_minutes * 60

    def login(self, name, password, now=None):
        """Return the user row, or None."""
        raise NotImplementedError("stage 6a")
