"""All the SQL of the project, one class per table group (Repository)."""


class RunRepository:
    def __init__(self, db):
        self.db = db

    def start(self, k, h, importance, lr):
        return self.db.write("INSERT INTO runs (k, h, importance, lr) VALUES (?, ?, ?, ?)", (k, h, importance, lr))

    def add_epoch(self, run_id, row):
        self.db.write("INSERT INTO epochs VALUES (?, ?, ?, ?)",
                      (run_id, row["epoch"], row["train_loss"], row["val_loss"]))

    def finish(self, run_id, val_loss, test_loss=None):
        self.db.write("UPDATE runs SET val_logloss = ?, test_logloss = ? WHERE id = ?", (val_loss, test_loss, run_id))

    def epochs(self, run_id):
        return self.db.read("SELECT epoch, train_loss, val_loss FROM epochs WHERE run_id = ? ORDER BY epoch", (run_id,))

    def all(self):
        return self.db.read("SELECT * FROM runs ORDER BY id DESC")


class RatingRepository:
    def __init__(self, db):
        self.db = db

    def replace_all(self, history):
        self.db.write("DELETE FROM ratings")
        self.db.write_many("INSERT INTO ratings (team, date, rating) VALUES (?, ?, ?)", history)

    def top(self, n=10):
        return self.db.read("SELECT team, ROUND(rating) AS rating FROM ratings r "
                            "WHERE date = (SELECT MAX(date) FROM ratings WHERE team = r.team) "
                            "GROUP BY team ORDER BY rating DESC LIMIT ?", (n,))

    def history(self, team, since="1990-01-01"):
        return self.db.read("SELECT date, rating FROM ratings WHERE team = ? AND date >= ? ORDER BY date",
                            (team, since))


class PredictionRepository:
    def __init__(self, db):
        self.db = db

    def add(self, username, home, away, neutral, answer):
        return self.db.write("INSERT INTO predictions (username, match, neutral, p_home, p_draw, p_away, "
                             "model_version) VALUES (?, ?, ?, ?, ?, ?, ?)",
                             (username, f"{home} - {away}", int(neutral), answer["home_win"], answer["draw"],
                              answer["away_win"], answer["model_version"]))

    def set_result(self, home, away, result):
        """The match was played: fill the result of the predictions still waiting for it."""
        self.db.write("UPDATE predictions SET result = ? WHERE match = ? AND result IS NULL",
                      (result, f"{home} - {away}"))

    def mine(self, username, limit=50):
        return self.db.read("SELECT id, match, p_home, p_draw, p_away, result, at FROM predictions "
                            "WHERE username = ? ORDER BY id DESC LIMIT ?", (username, limit))


class UserRepository:
    def __init__(self, db):
        self.db = db

    def add(self, username, salt, pw_hash, role):
        self.db.write("INSERT OR REPLACE INTO users (username, salt, pw_hash, role) VALUES (?, ?, ?, ?)",
                      (username, salt, pw_hash, role))

    def find(self, username):
        rows = self.db.read("SELECT username, salt, pw_hash, role FROM users WHERE username = ?", (username,))
        return rows[0] if rows else None

    def log_attempt(self, username, ok, at):
        self.db.write("INSERT INTO login_attempts (username, ok, at) VALUES (?, ?, ?)", (username, int(ok), at))

    def fails_since(self, username, since):
        """Failed tries after the last success, newer than `since`."""
        rows = self.db.read("SELECT COUNT(*) AS n FROM login_attempts WHERE username = ? AND ok = 0 AND at > ? "
                            "AND id > COALESCE((SELECT MAX(id) FROM login_attempts WHERE username = ? AND ok = 1), 0)",
                            (username, since, username))
        return rows[0]["n"]
