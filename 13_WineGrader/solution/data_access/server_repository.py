"""The server's SQL: access keys, the history of gradings, wines waiting for approval."""
import json


class ServerRepository:
    def __init__(self, db):
        self.db = db

    def add_key(self, name, key_hash, role):
        self.db.write("INSERT OR REPLACE INTO api_keys (name, key_hash, role) VALUES (?, ?, ?)",
                      (name, key_hash, role))

    def find_key(self, key_hash):
        rows = self.db.read("SELECT name, role FROM api_keys WHERE key_hash = ?", (key_hash,))
        return rows[0] if rows else None

    def add_grading(self, key_name, wine, answer):
        self.db.write("INSERT INTO gradings (key_name, wine, grade, confidence, model_version) "
                      "VALUES (?, ?, ?, ?, ?)",
                      (key_name, json.dumps(wine), answer["grade"], answer["confidence"], answer["model_version"]))

    def history(self, key_name, limit=50):
        rows = self.db.read("SELECT id, wine, grade, confidence, model_version, at FROM gradings "
                            "WHERE key_name = ? ORDER BY id DESC LIMIT ?", (key_name, limit))
        for r in rows:
            r["wine"] = json.loads(r["wine"])
        return rows

    def add_pending(self, key_name, wine, quality, flagged):
        return self.db.write("INSERT INTO pending_wines (key_name, wine, quality, flagged) VALUES (?, ?, ?, ?)",
                             (key_name, json.dumps(wine), int(quality), int(flagged)))

    def take_pending(self):
        """Hand the waiting wines to the training station, once."""
        rows = self.db.read("SELECT id, key_name, wine, quality, flagged, at FROM pending_wines ORDER BY id")
        if rows:
            self.db.write(f"DELETE FROM pending_wines WHERE id IN ({', '.join('?' * len(rows))})",
                          [r["id"] for r in rows])
        for r in rows:
            r["wine"] = json.loads(r["wine"])
        return rows
