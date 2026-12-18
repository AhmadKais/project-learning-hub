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
        raise NotImplementedError("stage 7a")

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
        raise NotImplementedError("stage 7a")
