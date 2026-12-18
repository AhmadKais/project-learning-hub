"""Turn bookings into numbers: log, rare values to "other", one-hot, scaling."""
import numpy as np
import pandas as pd

NUMBERS = ["lead_time", "stays_in_weekend_nights", "stays_in_week_nights", "adults",
           "children", "babies", "is_repeated_guest", "previous_cancellations",
           "previous_bookings_not_canceled", "days_in_waiting_list", "adr",
           "total_of_special_requests"]
CATEGORIES = ["hotel", "meal", "country", "market_segment", "distribution_channel",
              "reserved_room_type", "deposit_type", "customer_type", "arrival_date_month",
              "agent"]
GROUPED = ["country", "agent"]


class Encoder:
    def __init__(self, min_count=500):
        self.min_count = min_count
        self.values = {}
        self.mean = None
        self.std = None

    def clean(self, df):
        df = df.copy()
        df["agent"] = df["agent"].fillna(0).astype(int).astype(str)
        for c in CATEGORIES:
            df[c] = df[c].fillna("none").astype(str)
        for c in GROUPED:
            known = self.values.get(c)
            if known is not None:
                df[c] = df[c].where(df[c].isin(known), "other")
        return df

    def fit(self, df):
        self.values = {}
        df = self.clean(df)
        for c in CATEGORIES:
            counts = df[c].value_counts()
            if c in GROUPED:
                keep = counts[counts >= self.min_count].index
                df[c] = df[c].where(df[c].isin(keep), "other")
                counts = df[c].value_counts()
            self.values[c] = sorted(counts.index)
        X = self.raw_matrix(df)
        self.mean = X.mean(axis=0)
        self.std = X.std(axis=0)
        self.std[self.std == 0] = 1.0
        return self

    def raw_matrix(self, df):
        nums = np.log1p(df[NUMBERS].fillna(0).clip(lower=0).astype(float).values)
        cols = [nums]
        for c in CATEGORIES:
            v = df[c].values
            cols.append(np.column_stack([v == k for k in self.values[c]]).astype(float))
        return np.hstack(cols)

    def transform(self, df):
        if isinstance(df, dict):
            df = pd.DataFrame([df])
        X = self.raw_matrix(self.clean(df))
        return (X - self.mean) / self.std

    def feature_names(self):
        names = list(NUMBERS)
        for c in CATEGORIES:
            names += [f"{c}={k}" for k in self.values[c]]
        return names

    def to_dict(self):
        return {"min_count": self.min_count, "values": self.values,
                "mean": self.mean.tolist(), "std": self.std.tolist()}

    @staticmethod
    def from_dict(d):
        e = Encoder(d["min_count"])
        e.values = d["values"]
        e.mean = np.array(d["mean"])
        e.std = np.array(d["std"])
        return e
