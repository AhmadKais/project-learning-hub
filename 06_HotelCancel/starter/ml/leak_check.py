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
        raise NotImplementedError("stage 1")

    def scores(self, df, y):
        raise NotImplementedError("stage 1")

    def scan(self, df, y):
        raise NotImplementedError("stage 1")


def drop_leaks(df):
    raise NotImplementedError("stage 1")
