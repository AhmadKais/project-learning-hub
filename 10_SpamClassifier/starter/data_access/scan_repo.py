"""All SQL for the scans table."""
import json
from datetime import datetime

from data_access.db import LOCK


class ScanRepository:
    def __init__(self, con):
        self.con = con

    def add(self, subject, text, v):
        """v is a Verdict. Only the first 500 characters of the message are kept."""
        raise NotImplementedError("stage 7a")

    def get(self, scan_id):
        row = self.con.execute("SELECT * FROM scans WHERE id = ?", (scan_id,)).fetchone()
        return dict(row) if row else None

    def history(self, limit=100, verdict=None):
        raise NotImplementedError("stage 7a")

    def count_since(self, since):
        return self.con.execute("SELECT COUNT(*) FROM scans WHERE scanned_at >= ?",
                                (since,)).fetchone()[0]
