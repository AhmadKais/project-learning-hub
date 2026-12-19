"""Read the customers file and check every row. Undocumented codes become 'other' (code 0)."""
import csv

import numpy as np

RANGES = {"LIMIT_BAL": (1, 10_000_000), "SEX": (1, 2), "EDUCATION": (0, 6), "MARRIAGE": (0, 3),
          "AGE": (18, 100), "PAY": (-2, 9), "BILL": (-1_000_000, 10_000_000), "PAID": (0, 10_000_000)}


class DataError(Exception):
    pass


def range_of(field):
    for prefix in ("PAY_AMT", "BILL", "PAY"):
        if field.startswith(prefix):
            return RANGES["PAID" if prefix == "PAY_AMT" else prefix]
    return RANGES[field]


def check_customer(values, fields):
    """None if every value is a number in its range, else a message about the first bad one."""
    raise NotImplementedError("stage 1")


def clean_codes(row, fields):
    """EDUCATION 0, 4, 5, 6 and MARRIAGE 0, 3 are not explained by the dataset: all become 0 ('other')."""
    raise NotImplementedError("stage 1")


def read_customers(path, fields, with_label=True):
    """Return (ids, X as a float array in `fields` order, y, errors). A month file has no DEFAULT column."""
    raise NotImplementedError("stage 1")
