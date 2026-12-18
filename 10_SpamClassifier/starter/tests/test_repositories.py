import sqlite3

import pytest

from data_access.db import connect
from data_access.feedback_repo import FeedbackRepository
from data_access.scan_repo import ScanRepository
from model.spam_filter import Verdict


def verdict(v="spam", p=0.9):
    return Verdict(v, p, 0.5, "naive_bayes", "test", [{"token": "free", "weight": 1.0}], "", 3.0)


@pytest.fixture
def repos():
    con = connect()
    return ScanRepository(con), FeedbackRepository(con), con


def test_scan_saves_only_500_chars(repos):
    scans, _, _ = repos
    sid = scans.add("", "x" * 2000, verdict())
    row = scans.get(sid)
    assert len(row["body_excerpt"]) == 500 and row["verdict"] == "spam"


def test_history_filter_and_order(repos):
    scans, _, _ = repos
    scans.add("", "a", verdict("spam"))
    scans.add("", "b", verdict("ham", 0.1))
    assert [r["body_excerpt"] for r in scans.history()] == ["b", "a"]
    assert [r["body_excerpt"] for r in scans.history(verdict="ham")] == ["b"]


def test_feedback_and_error_rate(repos):
    scans, feedback, _ = repos
    ids = [scans.add("", f"m{i}", verdict()) for i in range(10)]
    feedback.add(ids[0], "ham")
    assert feedback.pending()[0]["label"] == "ham"
    assert feedback.false_positives() == 1
    assert feedback.error_rate_last_week(scans) == 0.1
    feedback.mark_used([feedback.pending()[0]["id"]])
    assert feedback.pending() == []


def test_foreign_key_and_check(repos):
    scans, feedback, con = repos
    with pytest.raises(sqlite3.IntegrityError):
        feedback.add(999, "ham")  # no such scan
    with pytest.raises(sqlite3.IntegrityError):
        scans.add("", "x", verdict("maybe"))


def test_sql_injection_is_just_text(repos):
    scans, _, _ = repos
    sid = scans.add("", "'; DROP TABLE scans; --", verdict())
    assert scans.get(sid)["body_excerpt"].startswith("'; DROP")
