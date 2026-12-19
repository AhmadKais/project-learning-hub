"""Passwords: a random salt and PBKDF2 from the standard library."""
import hashlib
import hmac
import secrets

ROUNDS = 200_000


def hash_password(password, salt=None):
    salt = salt or secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), bytes.fromhex(salt), ROUNDS)
    return salt, digest.hex()


def check_password(user, password):
    """user = a row of the users table, or None (then a dummy check, so it takes the same time)."""
    if user is None:
        hash_password(password, "00" * 16)
        return False
    _, digest = hash_password(password, user["salt"])
    return hmac.compare_digest(digest, user["password_hash"])
