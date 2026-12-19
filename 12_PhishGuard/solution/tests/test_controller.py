from phishguard.controllers.app_controller import AppController
from phishguard.controllers.scan_client import ServerError


class FakeView:
    def __init__(self):
        self.calls = []

    def __getattr__(self, name):
        return lambda *args: self.calls.append((name, args))


class FakeClient:
    key = ""

    def __init__(self, fail=False):
        self.fail, self.sent = fail, []

    def scan(self, url):
        if self.fail:
            raise ServerError("bad_key: unknown access key")
        return {"scan_id": 3, "verdict": "suspicious"}

    def feedback(self, scan_id, value):
        self.sent.append((scan_id, value))
        return {}


def make(fail=False):
    c = AppController(FakeClient(fail))
    c.view = FakeView()
    return c


def test_scan_shows_the_result():
    c = make()
    c.scan("  http://a.com ")
    assert [name for name, _ in c.view.calls] == ["clear_result", "show_result"]


def test_empty_address_and_server_error():
    c = make()
    c.scan("   ")
    assert c.view.calls[0][0] == "show_error"
    c = make(fail=True)
    c.scan("http://a.com")
    assert c.view.calls == [("clear_result", ()), ("show_error", ("bad_key: unknown access key",))]


def test_a_failed_scan_forgets_the_old_verdict():
    c = make()
    c.scan("http://a.com")
    c.client.fail = True
    c.scan("@@@")
    c.feedback("correct")
    assert c.client.sent == [] and ("clear_result", ()) in c.view.calls
    assert c.view.calls[-1] == ("show_error", ("scan an address first",))


def test_feedback_uses_the_last_scan(tmp_path):
    c = make()
    c.scan("http://a.com")
    c.feedback("wrong")
    assert c.client.sent == [(3, "wrong")]
    n = c.export_csv(tmp_path / "x.csv", [{"id": 1, "url": "http://a.com"}])
    assert n == 1 and "http://a.com" in (tmp_path / "x.csv").read_text()
