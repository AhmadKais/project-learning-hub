"""One connection for the whole program, with the settings we always want."""
import sqlite3
import threading
from pathlib import Path

SCHEMA = Path(__file__).with_name("schema.sql")


class Database:
    _open = {}

    @classmethod
    def get(cls, path):
        """Singleton per file: every part of the program shares one connection."""
        key = str(path)
        if key not in cls._open:
            cls._open[key] = cls(path)
        return cls._open[key]

    def __init__(self, path):
        self.conn = sqlite3.connect(str(path), check_same_thread=False)
        self.conn.row_factory = sqlite3.Row
        self.conn.execute("PRAGMA foreign_keys = ON")   # without it CASCADE does nothing
        if str(path) != ":memory:":
            self.conn.execute("PRAGMA journal_mode = WAL")
            self.conn.execute("PRAGMA synchronous = NORMAL")  # no disk flush after every history row
        self.conn.executescript(SCHEMA.read_text(encoding="utf-8"))
        self.lock = threading.Lock()

    def write(self, sql, params=()):
        with self.lock, self.conn:
            return self.conn.execute(sql, params).lastrowid

    def write_many(self, sql, rows):
        """Many rows in ONE transaction: one commit instead of thousands."""
        with self.lock, self.conn:
            return [self.conn.execute(sql, r).lastrowid for r in rows]

    def read(self, sql, params=()):
        with self.lock:
            return [dict(r) for r in self.conn.execute(sql, params).fetchall()]
