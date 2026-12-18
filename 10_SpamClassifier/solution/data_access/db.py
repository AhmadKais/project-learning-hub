"""Open the SQLite file with foreign keys on."""
import sqlite3
import threading
from pathlib import Path

SCHEMA = Path(__file__).with_name("schema.sql")
LOCK = threading.Lock()  # one writer at a time (the server has a thread per client)


def connect(path=":memory:"):
    con = sqlite3.connect(str(path), check_same_thread=False)
    con.row_factory = sqlite3.Row
    con.execute("PRAGMA foreign_keys = ON")
    if str(path) != ":memory:":
        con.execute("PRAGMA journal_mode = WAL")
    con.executescript(SCHEMA.read_text(encoding="utf-8"))
    return con
