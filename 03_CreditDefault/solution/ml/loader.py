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
    for name, v in zip(fields, values):
        low, high = range_of(name)
        if not isinstance(v, (int, float)) or isinstance(v, bool) or not low <= v <= high:
            return f"{name} = {v} is outside {low}..{high}"
    return None


def clean_codes(row, fields):
    """EDUCATION 0, 4, 5, 6 and MARRIAGE 0, 3 are not explained by the dataset: all become 0 ('other')."""
    row = list(row)
    e, m = fields.index("EDUCATION"), fields.index("MARRIAGE")
    row[e] = row[e] if row[e] in (1, 2, 3) else 0
    row[m] = row[m] if row[m] in (1, 2) else 0
    return row


def read_customers(path, fields, with_label=True):
    """Return (ids, X as a float array in `fields` order, y, errors). A month file has no DEFAULT column."""
    ids, rows, ys, errors = [], [], [], []
    with open(path, encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        if reader.fieldnames != ["ID"] + fields + (["DEFAULT"] if with_label else []):
            raise DataError(f"{path.name}: not the expected columns")
        for line, r in enumerate(reader, start=2):
            try:
                values = [int(r[c]) for c in fields]
                y = int(r["DEFAULT"]) if with_label else 0
            except ValueError:
                errors.append(f"line {line}: not a whole number")
                continue
            problem = check_customer(values, fields) or (None if y in (0, 1) else "DEFAULT must be 0 or 1")
            if problem:
                errors.append(f"line {line}: {problem}")
                continue
            ids.append(f"C{int(r['ID']):05d}")
            rows.append(clean_codes(values, fields))
            ys.append(y)
    return ids, np.array(rows, dtype=float), np.array(ys), errors
