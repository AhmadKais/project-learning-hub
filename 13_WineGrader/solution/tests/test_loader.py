import numpy as np
import pytest

import config
from ml.loader import DataError, check_row, find_duplicates, load_both, read_csv, to_grade

HEADER = ";".join(f'"{c}"' for c in ["fixed acidity", "volatile acidity", "citric acid", "residual sugar",
                                     "chlorides", "free sulfur dioxide", "total sulfur dioxide", "density",
                                     "pH", "sulphates", "alcohol", "quality"])
GOOD = "7.4;0.7;0;1.9;0.076;11;34;0.9978;3.51;0.56;9.4;5"


def write(tmp_path, *lines):
    p = tmp_path / "w.csv"
    p.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return p


def test_grades():
    assert [to_grade(q) for q in [3, 5, 6, 7, 9]] == [0, 0, 1, 2, 2]


def test_good_and_bad_rows(tmp_path):
    p = write(tmp_path, HEADER, GOOD, "7.4;abc;0;1.9;0.076;11;34;0.9978;3.51;0.56;9.4;5",
              "7.4;0.7;0;1.9;0.076;11;34;0.9978;15;0.56;9.4;5", "1;2;3")
    rows, errors = read_csv(p, 1, config)
    assert len(rows) == 1 and rows[0][0][-1] == 1.0 and rows[0][1] == 5
    assert len(errors) == 3 and "not a number" in errors[0] and "ph" in errors[1]


def test_wrong_columns_refused(tmp_path):
    with pytest.raises(DataError):
        read_csv(write(tmp_path, "a;b;c", GOOD), 0, config)


def test_big_file_refused(tmp_path, cfg):
    cfg.MAX_FILE = 10
    with pytest.raises(DataError):
        read_csv(write(tmp_path, HEADER, GOOD), 0, cfg)


def test_impossible_value():
    assert check_row([7.4, 0.7, 0, 1.9, -0.1, 11, 34, 0.99, 3.5, 0.5, 9.4, 1], config).startswith("chlorides")


def test_duplicates_point_to_the_first_copy():
    X = np.array([[1, 2], [3, 4], [1, 2], [1, 2]], dtype=float)
    assert find_duplicates(X, np.array([5, 6, 5, 7])).tolist() == [-1, -1, 0, -1]


def test_the_real_files():
    X, quality, errors = load_both(config)
    assert X.shape == (6497, 12) and not errors
    assert (find_duplicates(X, quality) >= 0).sum() == 1177
