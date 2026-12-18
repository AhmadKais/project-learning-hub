"""All SQL for the feedback table."""
from datetime import datetime, timedelta

from data_access.db import LOCK


class FeedbackRepository:
    def __init__(self, con):
        self.con = con

    def add(self, scan_id, correct_label):
        with LOCK, self.con:
            cur = self.con.execute(
                "INSERT INTO feedback (scan_id, correct_label, submitted_at) VALUES (?, ?, ?)",
                (scan_id, correct_label, datetime.now().isoformat(timespec="seconds")))
        return cur.lastrowid

    def pending(self):
        """Feedback not used for training yet, with the message excerpt."""
        rows = self.con.execute(
            "SELECT f.id, s.body_excerpt AS text, f.correct_label AS label FROM feedback f"
            " JOIN scans s ON s.id = f.scan_id WHERE f.used_in_training = 0"
            " ORDER BY f.submitted_at")
        return [dict(r) for r in rows]

    def mark_used(self, ids):
        with LOCK, self.con:
            self.con.executemany("UPDATE feedback SET used_in_training = 1 WHERE id = ?",
                                 [(i,) for i in ids])

    def false_positives(self):
        return self.con.execute(
            "SELECT COUNT(*) FROM feedback f JOIN scans s ON s.id = f.scan_id"
            " WHERE s.verdict = 'spam' AND f.correct_label = 'ham'").fetchone()[0]

    def error_rate_last_week(self, scans):
        """Share of last week's scans that users marked as wrong."""
        since = (datetime.now() - timedelta(days=7)).isoformat(timespec="seconds")
        wrong = self.con.execute("SELECT COUNT(*) FROM feedback WHERE submitted_at >= ?",
                                 (since,)).fetchone()[0]
        total = scans.count_since(since)
        return wrong / total if total else 0.0
