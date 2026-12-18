from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def imports(folder):
    text = ""
    for f in (ROOT / folder).glob("*.py"):
        text += "\n".join(l for l in f.read_text(encoding="utf-8").splitlines()
                          if l.startswith(("import ", "from ")) or l.startswith("    from "))
    return text


def test_model_has_no_gui_db_or_network():
    text = imports("model")
    for bad in ("tkinter", "sqlite3", "socket", "ssl", "data_access", "server", "view", "sklearn",
                "pickle"):
        assert bad not in text, bad


def test_view_has_no_sql_or_model_math():
    text = imports("view")
    for bad in ("sqlite3", "data_access", "model.", "socket"):
        assert bad not in text, bad
