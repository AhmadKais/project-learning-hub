"""All the SQL of the project. Every value goes in with ? - never inside the text."""
import time


def now():
    return time.strftime("%Y-%m-%d %H:%M:%S")


class UserRepository:
    def __init__(self, db):
        self.db = db

    def add(self, name, salt, password_hash, role):
        return self.db.write("INSERT INTO users (name, salt, password_hash, role, created_at) "
                             "VALUES (?, ?, ?, ?, ?)", (name, salt, password_hash, role, now()))

    def get(self, name):
        rows = self.db.read("SELECT * FROM users WHERE name = ?", (name,))
        return rows[0] if rows else None

    def log_attempt(self, name, ok, at):
        self.db.write("INSERT INTO login_attempts (name, ok, at) VALUES (?, ?, ?)", (name, int(ok), at))

    def fails_since(self, name, since):
        """Failed tries after the last success, newer than `since`."""
        rows = self.db.read("SELECT COUNT(*) AS n FROM login_attempts WHERE name = ? AND ok = 0 AND at > ? "
                            "AND id > COALESCE((SELECT MAX(id) FROM login_attempts WHERE name = ? AND ok = 1), 0)",
                            (name, since, name))
        return rows[0]["n"]


class PeopleRepository:
    def __init__(self, db):
        self.db = db

    def add(self, name, source, photos, consent_date=None):
        return self.db.write("INSERT INTO people (name, source, consent_date, photos, created_at) "
                             "VALUES (?, ?, ?, ?, ?)", (name, source, consent_date, photos, now()))

    def all(self):
        return self.db.read("SELECT name, source, consent_date, photos FROM people ORDER BY name")

    def names(self):
        return {r["name"] for r in self.all()}

    def delete(self, name):
        self.db.write("DELETE FROM people WHERE name = ?", (name,))


class RunRepository:
    def __init__(self, db):
        self.db = db

    def start(self, k, lr, lam, user_id=None):
        return self.db.write("INSERT INTO runs (user_id, k, lr, lam, created_at) VALUES (?, ?, ?, ?, ?)",
                             (user_id, k, lr, lam, now()))

    def add_epoch(self, run_id, epoch, train_loss, val_loss, val_acc):
        self.db.write("INSERT INTO epochs VALUES (?, ?, ?, ?, ?)",
                      (run_id, epoch, float(train_loss), float(val_loss), float(val_acc)))

    def finish(self, run_id, val_acc, test_acc=None, known_accepted=None, strangers_rejected=None):
        self.db.write("UPDATE runs SET val_acc = ?, test_acc = ?, known_accepted = ?, strangers_rejected = ? "
                      "WHERE id = ?", (val_acc, test_acc, known_accepted, strangers_rejected, run_id))

    def epochs(self, run_id):
        return self.db.read("SELECT * FROM epochs WHERE run_id = ? ORDER BY epoch", (run_id,))

    def compare_k(self):
        """The query of the proposal: the best validation accuracy for every k."""
        return self.db.read("SELECT k, MAX(val_acc) AS best_val_acc, COUNT(*) AS runs "
                            "FROM runs GROUP BY k ORDER BY k")

    def delete(self, run_id):
        self.db.write("DELETE FROM runs WHERE id = ?", (run_id,))


class RequestRepository:
    def __init__(self, db):
        self.db = db

    def add(self, user_name, result, confidence, recon_error, model_version):
        return self.db.write("INSERT INTO requests (user_name, result, confidence, recon_error, model_version, "
                             "created_at) VALUES (?, ?, ?, ?, ?, ?)",
                             (user_name, result, confidence, recon_error, model_version, now()))

    def results_by_day(self):
        """How often each answer was given - 'unknown' too often means t_prob is too strict."""
        return self.db.read("SELECT substr(created_at, 1, 10) AS day, "
                            "SUM(result = 'unknown') AS unknown, SUM(result = 'not_a_face') AS not_a_face, "
                            "SUM(result NOT IN ('unknown', 'not_a_face')) AS known, COUNT(*) AS total "
                            "FROM requests GROUP BY day ORDER BY day DESC")
