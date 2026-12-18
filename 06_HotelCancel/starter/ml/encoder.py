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
        raise NotImplementedError("stage 2")

    def fit(self, df):
        raise NotImplementedError("stage 2")

    def raw_matrix(self, df):
        raise NotImplementedError("stage 2")

    def transform(self, df):
        raise NotImplementedError("stage 2")

    def feature_names(self):
        raise NotImplementedError("stage 2")

    def to_dict(self):
        raise NotImplementedError("stage 2")

    @staticmethod
    def from_dict(d):
        raise NotImplementedError("stage 2")
