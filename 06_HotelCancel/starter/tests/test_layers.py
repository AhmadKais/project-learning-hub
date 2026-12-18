from pathlib import Path

ML = Path(__file__).resolve().parent.parent / "ml"
FORBIDDEN = ["import tkinter", "import socket", "import ssl", "import sqlite3"]


def test_ml_has_no_gui_or_network():
    for path in ML.glob("*.py"):
        text = path.read_text(encoding="utf-8")
        for bad in FORBIDDEN:
            assert bad not in text, f"{path.name} has '{bad}'"
