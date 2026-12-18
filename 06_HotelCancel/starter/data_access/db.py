"""Open the SQLite file and create the tables."""
import sqlite3
from pathlib import Path

SCHEMA = Path(__file__).with_name("schema.sql")


def connect(path):
    con = sqlite3.connect(str(path), check_same_thread=False)
    con.row_factory = sqlite3.Row
    con.execute("PRAGMA journal_mode=WAL")  # faster saves, readers do not wait
    con.execute("PRAGMA synchronous=NORMAL")
    con.executescript(SCHEMA.read_text(encoding="utf-8"))
    return con
