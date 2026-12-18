"""Passwords with bcrypt, and a lock after too many wrong tries."""
import time

import bcrypt


def hash_password(password):
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()


DUMMY = bcrypt.hashpw(b"dummy", bcrypt.gensalt()).decode()


class Auth:
    def __init__(self, users, max_fails=5, lock_minutes=15):
        self.users = users
        self.max_fails = max_fails
        self.lock_seconds = lock_minutes * 60

    def login(self, name, password, now=None):
        """Return the user row, or None."""
        now = now or time.time()
        user = self.users.get(name)
        if user is None:
            bcrypt.checkpw(b"x", DUMMY.encode())  # takes as long as a real check
            return None
        if user["locked_until"] > now:
            return None
        if bcrypt.checkpw(password.encode(), user["password_hash"].encode()):
            self.users.set_fails(user["id"], 0)
            return user
        fails = user["fails"] + 1
        if fails >= self.max_fails:
            self.users.set_fails(user["id"], 0, now + self.lock_seconds)
        else:
            self.users.set_fails(user["id"], fails)
        return None
