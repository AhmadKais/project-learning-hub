"""Read the two UCI files, check every row, join red and white, find exact duplicates."""
import csv

import numpy as np

COLUMNS = ["fixed acidity", "volatile acidity", "citric acid", "residual sugar", "chlorides",
           "free sulfur dioxide", "total sulfur dioxide", "density", "pH", "sulphates",
           "alcohol", "quality"]


class DataError(Exception):
    pass


def to_grade(quality):
    if quality <= 5:
        return 0
    return 1 if quality == 6 else 2


def check_row(values, cfg):
    for name, v in zip(cfg.FEATURES, values):
        low, high = cfg.RANGES[name]
        if not low <= v <= high:
            return f"{name} = {v} is outside {low}..{high}"
    return None


def read_csv(path, is_red, cfg):
    if path.stat().st_size > cfg.MAX_FILE:
        raise DataError(f"{path.name} is bigger than {cfg.MAX_FILE} bytes")
    rows, errors = [], []
    with open(path, encoding="utf-8", newline="") as f:
        reader = csv.reader(f, delimiter=";")
        header = next(reader, [])
        if [h.strip() for h in header] != COLUMNS:
            raise DataError(f"{path.name}: the columns are not the 12 UCI columns")
        for line, row in enumerate(reader, start=2):
            if len(row) != 12:
                errors.append(f"line {line}: {len(row)} columns")
                continue
            try:
                numbers = [float(x) for x in row]
            except ValueError:
                errors.append(f"line {line}: not a number")
                continue
            values = numbers[:11] + [float(is_red)]
            problem = check_row(values, cfg)
            if problem or not 0 <= numbers[11] <= 10:
                errors.append(f"line {line}: {problem or 'quality outside 0..10'}")
                continue
            rows.append((values, int(numbers[11])))
    return rows, errors


def load_both(cfg):
    red, e1 = read_csv(cfg.RED_CSV, 1, cfg)
    white, e2 = read_csv(cfg.WHITE_CSV, 0, cfg)
    rows = red + white
    X = np.array([r[0] for r in rows])
    quality = np.array([r[1] for r in rows])
    return X, quality, e1 + e2


def find_duplicates(X, quality):
    """dup_of[i] = the index of the first identical row, or -1 for the first copy."""
    first = {}
    dup_of = np.full(len(X), -1)
    for i, (row, q) in enumerate(zip(X, quality)):
        key = tuple(row) + (q,)
        if key in first:
            dup_of[i] = first[key]
        else:
            first[key] = i
    return dup_of


def outliers(X, cfg):
    z = np.abs(X - X.mean(axis=0)) / (X.std(axis=0) + 1e-12)
    rows, cols = np.nonzero(z > cfg.OUTLIER_STD)
    return [(int(r), cfg.FEATURES[c], float(X[r, c])) for r, c in zip(rows, cols)]
