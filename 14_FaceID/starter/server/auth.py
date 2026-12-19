"""Passwords: a random salt and PBKDF2 from the standard library."""
import hashlib
import hmac
import secrets

ROUNDS = 200_000


def hash_password(password, salt=None):
    raise NotImplementedError("stage 6a")


def check_password(user, password):
    """user = a row of the users table, or None (then a dummy check, so it takes the same time)."""
    raise NotImplementedError("stage 6a")
