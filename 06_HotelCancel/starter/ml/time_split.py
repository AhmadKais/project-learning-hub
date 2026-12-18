"""Split the bookings by arrival date: past for training, future for testing."""
import numpy as np

from ml.dataset import year_month


class TimeSplit:
    def __init__(self, val_from=201701, test_from=201704):
        self.val_from = val_from
        self.test_from = test_from

    def indexes(self, df):
        raise NotImplementedError("stage 2")

    def split(self, df, y):
        raise NotImplementedError("stage 2")


def random_indexes(n, seed=42):
    """Only to compare with the time split: 70/15/15 at random."""
    raise NotImplementedError("stage 2")
