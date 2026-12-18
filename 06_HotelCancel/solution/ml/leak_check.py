"""Find columns that give away the answer."""
import pandas as pd

# written after the booking is made, so the model may not use them
AFTER_BOOKING = ["reservation_status", "reservation_status_date", "assigned_room_type",
                 "booking_changes", "required_car_parking_spaces"]


class LeakCheck:
    def __init__(self, limit=0.98):
        self.limit = limit

    def column_score(self, values, y):
        """Accuracy of guessing the usual answer for each value of one column."""
        v = pd.Series(values)
        if pd.api.types.is_numeric_dtype(v) and v.nunique() > 30:
            v = pd.qcut(v, 20, labels=False, duplicates="drop")
        v = v.astype(str)
        rate = pd.DataFrame({"v": v, "y": y}).groupby("v")["y"].mean()
        guess = (v.map(rate) >= 0.5).astype(int)
        return float((guess.values == y).mean())

    def scores(self, df, y):
        s = {c: self.column_score(df[c].values, y) for c in df.columns}
        return sorted(s.items(), key=lambda t: -t[1])

    def scan(self, df, y):
        return [(c, s) for c, s in self.scores(df, y) if s > self.limit]


def drop_leaks(df):
    return df.drop(columns=[c for c in AFTER_BOOKING if c in df.columns])
