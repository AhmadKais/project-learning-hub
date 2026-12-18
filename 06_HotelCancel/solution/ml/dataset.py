"""Load the bookings file."""
import pandas as pd

MONTHS = ["January", "February", "March", "April", "May", "June", "July",
          "August", "September", "October", "November", "December"]


def load_bookings(path):
    df = pd.read_csv(path)
    y = df["is_canceled"].values.astype(int)
    return df.drop(columns=["is_canceled"]), y


def year_month(df):
    # 2016 and "March" -> 201603
    month = df["arrival_date_month"].map({m: i + 1 for i, m in enumerate(MONTHS)})
    return (df["arrival_date_year"] * 100 + month).values
