"""Access keys: long random strings. The server keeps only their sha256."""
import hashlib
import secrets


def new_key():
    return secrets.token_urlsafe(24)


def key_hash(key):
    return hashlib.sha256(str(key).encode("utf-8")).hexdigest()
