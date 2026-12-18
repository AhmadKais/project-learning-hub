from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CODE = [p for p in ROOT.rglob("*.py") if "tests" not in p.parts]


def imports(path):
    return [line.strip() for line in path.read_text(encoding="utf-8").splitlines()
            if line.strip().startswith(("import ", "from "))]


def test_never_visits_the_scanned_url():
    for p in CODE:
        text = p.read_text(encoding="utf-8")
        assert "urlopen" not in text and "import requests" not in text, p


def test_socket_only_in_server_and_client():
    allowed = {"socket_server.py", "scan_client.py"}
    for p in CODE:
        if any(line.startswith(("import socket", "import ssl")) for line in imports(p)):
            assert p.name in allowed, p


def test_ml_and_data_have_no_gui_and_no_pickle():
    for p in CODE:
        if "ml" in p.parts or "data" in p.parts:
            text = "\n".join(imports(p))
            assert "tkinter" not in text and "pickle" not in text and "joblib" not in text, p
