"""Load the bookings file."""
import pandas as pd

MONTHS = ["January", "February", "March", "April", "May", "June", "July",
          "August", "September", "October", "November", "December"]


def load_bookings(path):
    raise NotImplementedError("stage 1")


def year_month(df):
    # 2016 and "March" -> 201603
    raise NotImplementedError("stage 1")
