"""All the SQL of the project is here. Always with ? parameters."""
import threading

LOCK = threading.Lock()


class UserRepository:
    def __init__(self, con):
        self.con = con

    def add(self, name, password_hash, role="reception"):
        with LOCK, self.con:
            self.con.execute("INSERT INTO users(name, password_hash, role) VALUES (?, ?, ?)",
                             (name, password_hash, role))

    def get(self, name):
        return self.con.execute("SELECT * FROM users WHERE name = ?", (name,)).fetchone()

    def set_fails(self, user_id, fails, locked_until=0):
        with LOCK, self.con:
            self.con.execute("UPDATE users SET fails = ?, locked_until = ? WHERE id = ?",
                             (fails, locked_until, user_id))


class BookingRepository:
    def __init__(self, con):
        self.con = con

    def add(self, b, prob, user_id=None):
        nights = b["stays_in_weekend_nights"] + b["stays_in_week_nights"]
        with LOCK, self.con:
            cur = self.con.execute(
                "INSERT INTO bookings(ref, arrival, lead_time, nights, segment, deposit,"
                " cancel_prob, user_id) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                (b.get("ref", ""), b["arrival_date"], b["lead_time"], nights,
                 b["market_segment"], b["deposit_type"], prob, user_id))
        return cur.lastrowid

    def by_date(self, day):
        rows = self.con.execute("SELECT * FROM bookings WHERE arrival = ? "
                                "ORDER BY cancel_prob DESC", (day,)).fetchall()
        return [dict(r) for r in rows]

    def forecast(self, day):
        # expected number of cancellations = sum of the risks
        row = self.con.execute("SELECT COUNT(*), SUM(cancel_prob) FROM bookings "
                               "WHERE arrival = ?", (day,)).fetchone()
        return row[0], row[1] or 0.0


class RunRepository:
    def __init__(self, con):
        self.con = con

    def add(self, model, test_auc, threshold, folder, history):
        with LOCK, self.con:
            cur = self.con.execute("INSERT INTO runs(model, test_auc, threshold, folder) "
                                   "VALUES (?, ?, ?, ?)", (model, test_auc, threshold, folder))
            rows = [(cur.lastrowid, h["epoch"], h["train_loss"], h["val_loss"], h["val_auc"])
                    for h in history]
            self.con.executemany("INSERT INTO epochs VALUES (?, ?, ?, ?, ?)", rows)
        return cur.lastrowid

    def all(self):
        return [dict(r) for r in self.con.execute("SELECT * FROM runs ORDER BY id DESC")]
