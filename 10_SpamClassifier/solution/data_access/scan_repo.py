"""All SQL for the scans table."""
import json
from datetime import datetime

from data_access.db import LOCK


class ScanRepository:
    def __init__(self, con):
        self.con = con

    def add(self, subject, text, v):
        """v is a Verdict. Only the first 500 characters of the message are kept."""
        with LOCK, self.con:
            cur = self.con.execute(
                "INSERT INTO scans (subject, body_excerpt, scanned_at, probability, threshold,"
                " verdict, model_name, model_version, top_reasons, elapsed_ms)"
                " VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                (subject, text[:500], datetime.now().isoformat(timespec="seconds"), v.probability,
                 v.threshold, v.verdict, v.model, v.model_version, json.dumps(v.top_reasons),
                 v.elapsed_ms))
        return cur.lastrowid

    def get(self, scan_id):
        row = self.con.execute("SELECT * FROM scans WHERE id = ?", (scan_id,)).fetchone()
        return dict(row) if row else None

    def history(self, limit=100, verdict=None):
        sql = "SELECT id, subject, body_excerpt, verdict, probability, threshold, scanned_at FROM scans"
        args = []
        if verdict in ("ham", "spam"):
            sql += " WHERE verdict = ?"
            args.append(verdict)
        sql += " ORDER BY scanned_at DESC, id DESC LIMIT ?"
        args.append(int(limit))
        return [dict(r) for r in self.con.execute(sql, args)]

    def count_since(self, since):
        return self.con.execute("SELECT COUNT(*) FROM scans WHERE scanned_at >= ?",
                                (since,)).fetchone()[0]
