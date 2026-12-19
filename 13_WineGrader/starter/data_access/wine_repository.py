"""All the SQL about wines."""
import numpy as np

FEATURE_COLUMNS = ["fixed_acidity", "volatile_acidity", "citric_acid", "residual_sugar", "chlorides",
                   "free_so2", "total_so2", "density", "ph", "sulphates", "alcohol", "is_red"]
GRADES = ["low", "medium", "high"]
COLS = ", ".join(FEATURE_COLUMNS)
INSERT = (f"INSERT INTO wines ({COLS}, quality, grade, source, approved, flagged) "
          f"VALUES ({', '.join('?' * 17)})")


def grade_name(quality):
    return GRADES[0] if quality <= 5 else GRADES[1] if quality == 6 else GRADES[2]


class WineRepository:
    def __init__(self, db):
        self.db = db

    def add_many(self, X, quality, dup_of, source="uci"):
        raise NotImplementedError("stage 1")

    def add_manual(self, values, quality, flagged):
        row = [float(v) for v in values] + [int(quality), grade_name(quality), "manual", 0, int(flagged)]
        return self.db.write(INSERT, row)

    def approve(self, wine_id):
        self.db.write("UPDATE wines SET approved = 1 WHERE id = ? AND source = 'manual'", (wine_id,))

    def waiting(self):
        return self.db.read(f"SELECT id, {COLS}, quality, flagged FROM wines WHERE approved = 0 ORDER BY id")

    def training_set(self):
        """Every wine that may be learned from: not a copy, and approved."""
        raise NotImplementedError("stage 1")

    def count(self):
        return self.db.read("SELECT COUNT(*) AS n FROM wines")[0]["n"]

    def duplicates(self):
        raise NotImplementedError("stage 2")

    def by_grade(self):
        return self.db.read("SELECT grade, is_red, COUNT(*) AS n FROM wines WHERE dup_of IS NULL "
                            "GROUP BY grade, is_red ORDER BY grade, is_red")
