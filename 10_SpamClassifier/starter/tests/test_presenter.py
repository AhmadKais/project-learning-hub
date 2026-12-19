from presenter.presenter import Presenter
from presenter.scan_client import ServerError


class FakeView:
    def __init__(self):
        self.calls = []

    def __getattr__(self, name):
        return lambda *args: self.calls.append((name, args))


class FakeClient:
    key = ""

    def __init__(self, fail=False):
        self.fail = fail
        self.sent = []

    def classify(self, text):
        if self.fail:
            raise ServerError("bad_key: unknown access key")
        return {"verdict": "spam", "scan_id": 7, "alert": True, "probability": 0.9}

    def feedback(self, scan_id, label):
        self.sent.append((scan_id, label))
        return {"feedback_id": 1}

    def history(self, limit, verdict):
        return []


def test_check_shows_verdict_and_alert():
    view = FakeView()
    Presenter(view, FakeClient(), {}).on_check("win now")
    names = [c[0] for c in view.calls]
    assert names == ["show_verdict", "show_message", "show_history"]


def test_empty_message_is_an_error():
    view = FakeView()
    Presenter(view, FakeClient(), {}).on_check("   ")
    assert view.calls[0][0] == "show_error"


def test_server_error_is_shown_not_raised():
    view = FakeView()
    Presenter(view, FakeClient(fail=True), {}).on_check("hi")
    assert view.calls == [("show_error", ("bad_key: unknown access key",))]


def test_feedback_sends_the_other_label():
    client = FakeClient()
    p = Presenter(FakeView(), client, {})
    p.on_check("win now")
    p.on_feedback()
    p.on_feedback()             # a second press must not count the same message twice
    assert client.sent == [(7, "ham")]
