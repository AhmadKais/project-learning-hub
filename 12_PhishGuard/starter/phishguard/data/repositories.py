"""All the SQL of PhishGuard. Every query uses ? parameters - the URL is attacker input."""
import json
from datetime import datetime


def now():
    return datetime.now().isoformat(timespec="seconds")


class ScanRepository:
    def __init__(self, db):
        self.db = db

    def add(self, r):
        """r is a ScanResult. Saves the scan and its 18 feature rows."""
        raise NotImplementedError("stage 7a")

    def history(self, limit=200):
        raise NotImplementedError("stage 7a")

    def set_feedback(self, scan_id, feedback):
        raise NotImplementedError("stage 7a")

    def delete_all(self):
        self.db.write("DELETE FROM scans")  # features_log goes too (CASCADE)

    def daily_stats(self):
        return self.db.read(
            "SELECT substr(scanned_at, 1, 10) AS day, COUNT(*) AS scans,"
            " SUM(CASE WHEN verdict = 'suspicious' THEN 1 ELSE 0 END) AS flagged,"
            " ROUND(AVG(elapsed_ms), 2) AS avg_ms FROM scans GROUP BY day ORDER BY day DESC")

    def wrong_features(self):
        """Which features pushed the scans the users marked as wrong."""
        raise NotImplementedError("stage 7a")


class RunRepository:
    def __init__(self, db):
        self.db = db

    def add(self, model_type, params, result, history=()):
        cur = self.db.write(
            "INSERT INTO training_runs (started_at, model_type, lr, reg, epochs, n_trees, max_depth,"
            " n_train, threshold, val_f1, duration_sec, model_version) VALUES"
            " (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (now(), model_type, params.get("lr"), params.get("reg"), len(history) or None,
             params.get("n_trees"), params.get("max_depth"), result["n_train"],
             result["threshold"], result["val_f1"], result["duration"], result["version"]))
        self.db.write_many("INSERT INTO run_metrics VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                           [(cur.lastrowid, h["epoch"], h["train_loss"], h["val_loss"],
                             h["val_precision"], h["val_recall"], h["val_f1"], h["lr"])
                            for h in history])
        return cur.lastrowid

    def set_test(self, run_id, m):
        self.db.write("UPDATE training_runs SET test_precision = ?, test_recall = ?, test_f1 = ?"
                      " WHERE id = ?", (m["precision"], m["recall"], m["f1"], run_id))

    def compare(self):
        return self.db.read(
            "SELECT model_type, lr, reg, n_trees, max_depth, ROUND(threshold, 2) AS thr,"
            " ROUND(test_precision, 3) AS precision, ROUND(test_recall, 3) AS recall,"
            " ROUND(test_f1, 3) AS f1, ROUND(duration_sec, 1) AS seconds FROM training_runs"
            " WHERE test_f1 IS NOT NULL ORDER BY test_f1 DESC")


class DatasetRepository:
    def __init__(self, db):
        self.db = db

    def save_split(self, df, parts, source="hannousse-2021"):
        self.db.write("DELETE FROM dataset_urls")
        rows = []
        for name, idx in zip(("train", "val", "test"), parts):
            for i in idx:
                rows.append((df["url"].iloc[i], df["domain"].iloc[i], int(df["label"].iloc[i]),
                             source, name, now()))
        self.db.write_many("INSERT INTO dataset_urls (url, registrable_domain, label, source, split,"
                           " added_at) VALUES (?, ?, ?, ?, ?, ?)", rows)

    def leaking_domains(self):
        """The sanity query of the proposal: must return zero rows."""
        raise NotImplementedError("stage 7a")


class KeyRepository:
    """Access keys. Only the sha256 of a key is stored, never the key."""

    def __init__(self, db):
        self.db = db

    def add(self, name, key_hash, role):
        self.db.write("INSERT INTO access_keys (name, key_hash, role, created_at) VALUES (?, ?, ?, ?)",
                      (name, key_hash, role, now()))

    def role_of(self, key_hash):
        rows = self.db.read("SELECT role FROM access_keys WHERE key_hash = ?", (key_hash,))
        return rows[0]["role"] if rows else None
