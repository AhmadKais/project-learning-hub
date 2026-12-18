"""Split the bookings by arrival date: past for training, future for testing."""
import numpy as np

from ml.dataset import year_month


class TimeSplit:
    def __init__(self, val_from=201701, test_from=201704):
        self.val_from = val_from
        self.test_from = test_from

    def indexes(self, df):
        ym = year_month(df)
        train = np.where(ym < self.val_from)[0]
        val = np.where((ym >= self.val_from) & (ym < self.test_from))[0]
        test = np.where(ym >= self.test_from)[0]
        return train, val, test

    def split(self, df, y):
        parts = []
        for idx in self.indexes(df):
            parts.append((df.iloc[idx].reset_index(drop=True), y[idx]))
        return parts


def random_indexes(n, seed=42):
    """Only to compare with the time split: 70/15/15 at random."""
    order = np.random.default_rng(seed).permutation(n)
    a, b = int(n * 0.7), int(n * 0.85)
    return order[:a], order[a:b], order[b:]
