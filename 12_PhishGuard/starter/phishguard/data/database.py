"""One SQLite connection per file for the whole program (Singleton)."""
import sqlite3
import threading
from pathlib import Path

SCHEMA = Path(__file__).with_name("schema.sql")


class Database:
    _instances = {}
    _guard = threading.Lock()

    def __init__(self, path):
        self.con = sqlite3.connect(str(path), check_same_thread=False)
        self.con.row_factory = sqlite3.Row
        self.con.execute("PRAGMA foreign_keys = ON")  # or ON DELETE CASCADE does nothing
        if str(path) != ":memory:":
            self.con.execute("PRAGMA journal_mode = WAL")
        self.con.executescript(SCHEMA.read_text(encoding="utf-8"))
        self.lock = threading.Lock()  # one writer at a time

    @classmethod
    def get(cls, path):
        with cls._guard:
            key = str(path)
            if key == ":memory:" or key not in cls._instances:
                db = Database(path)
                if key == ":memory:":
                    return db
                cls._instances[key] = db
            return cls._instances[key]

    def write(self, sql, args=()):
        with self.lock, self.con:
            return self.con.execute(sql, args)

    def write_many(self, sql, rows):
        with self.lock, self.con:
            self.con.executemany(sql, rows)

    def read(self, sql, args=()):
        return [dict(r) for r in self.con.execute(sql, args)]
