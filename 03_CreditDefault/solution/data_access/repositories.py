"""All the SQL of the project, one class per table group (Repository)."""
import json


class RunRepository:
    def __init__(self, db):
        self.db = db

    def start(self, model, settings):
        return self.db.write("INSERT INTO runs (model, settings) VALUES (?, ?)", (model, json.dumps(settings)))

    def add_epoch(self, run_id, row):
        self.db.write("INSERT INTO epochs VALUES (?, ?, ?, ?, ?, ?)", (run_id, row["epoch"], row["train_loss"],
                      row["val_loss"], row["train_auc"], row["val_auc"]))

    def finish(self, run_id, val_auc, threshold):
        self.db.write("UPDATE runs SET val_auc = ?, threshold = ? WHERE id = ?", (val_auc, threshold, run_id))

    def epochs(self, run_id):
        return self.db.read("SELECT * FROM epochs WHERE run_id = ? ORDER BY epoch", (run_id,))

    def all(self):
        return self.db.read("SELECT * FROM runs ORDER BY id DESC")


class ScoreRepository:
    def __init__(self, db):
        self.db = db

    def save_many(self, rows):
        """rows: (customer_ref, risk, call, reasons list, model_version). A new score replaces the old one
        but keeps who already called the customer."""
        self.db.write_many("INSERT INTO scores (customer_ref, risk, call, reasons, model_version) "
                           "VALUES (?, ?, ?, ?, ?) ON CONFLICT(customer_ref) DO UPDATE SET risk = excluded.risk, "
                           "call = excluded.call, reasons = excluded.reasons, model_version = excluded.model_version, "
                           "scored_at = datetime('now', 'localtime')",
                           [(ref, risk, int(call), json.dumps(reasons), version)
                            for ref, risk, call, reasons, version in rows])

    def risk_list(self, part=0.10):
        """The top part of the customers by risk, the riskiest first."""
        rows = self.db.read("SELECT customer_ref, risk, reasons, contacted_by, contacted_at FROM scores "
                            "ORDER BY risk DESC LIMIT MAX(1, (SELECT CAST(COUNT(*) * ? AS INTEGER) FROM scores))",
                            (part,))
        for r in rows:
            r["reasons"] = json.loads(r["reasons"])
        return rows

    def mark_contacted(self, customer_ref, username):
        """Only the first agent marks it - so two agents do not call the same customer."""
        with self.db.lock, self.db.conn:
            cur = self.db.conn.execute("UPDATE scores SET contacted_by = ?, contacted_at = datetime('now', "
                                       "'localtime') WHERE customer_ref = ? AND contacted_by IS NULL",
                                       (username, customer_ref))
        return cur.rowcount == 1

    def find(self, customer_ref):
        rows = self.db.read("SELECT * FROM scores WHERE customer_ref = ?", (customer_ref,))
        return rows[0] if rows else None

    def count(self):
        return self.db.read("SELECT COUNT(*) AS n FROM scores")[0]["n"]


class UserRepository:
    def __init__(self, db):
        self.db = db

    def add(self, username, pw_hash, role):
        self.db.write("INSERT OR REPLACE INTO users (username, pw_hash, role) VALUES (?, ?, ?)",
                      (username, pw_hash, role))

    def find(self, username):
        rows = self.db.read("SELECT username, pw_hash, role FROM users WHERE username = ?", (username,))
        return rows[0] if rows else None

    def log_attempt(self, username, ok, at):
        self.db.write("INSERT INTO login_attempts (username, ok, at) VALUES (?, ?, ?)", (username, int(ok), at))

    def fails_since(self, username, since):
        """Failed tries newer than `since` and after (by id) the last successful one."""
        rows = self.db.read("SELECT COUNT(*) AS n FROM login_attempts WHERE username = ? AND ok = 0 AND at > ? "
                            "AND id > COALESCE((SELECT MAX(id) FROM login_attempts WHERE username = ? AND ok = 1), 0)",
                            (username, since, username))
        return rows[0]["n"]

    def log_export(self, username, n):
        self.db.write("INSERT INTO exports (username, rows) VALUES (?, ?)", (username, n))

    def exports(self):
        return self.db.read("SELECT username, rows, at FROM exports ORDER BY id DESC")
