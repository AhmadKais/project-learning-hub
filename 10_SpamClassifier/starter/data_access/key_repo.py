"""All SQL for the access keys. Only the sha256 of a key is stored, never the key."""
from datetime import datetime

from data_access.db import LOCK


class KeyRepository:
    def __init__(self, con):
        self.con = con

    def add(self, name, key_hash, role):
        with LOCK, self.con:
            self.con.execute("INSERT INTO access_keys (name, key_hash, role, created_at) VALUES (?, ?, ?, ?)",
                             (name, key_hash, role, datetime.now().isoformat(timespec="seconds")))

    def role_of(self, key_hash):
        row = self.con.execute("SELECT role FROM access_keys WHERE key_hash = ?", (key_hash,)).fetchone()
        return row["role"] if row else None
