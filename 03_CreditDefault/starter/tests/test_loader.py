import numpy as np
import pytest

import config
from ml.loader import DataError, check_customer, clean_codes, read_customers
from tests.conftest import make_customers, write_csv


def test_read_and_ids(tmp_path):
    X, y = make_customers(20)
    ids, X2, y2, errors = read_customers(write_csv(tmp_path / "c.csv", X, y), config.FIELDS)
    assert ids[:2] == ["C00001", "C00002"] and errors == []
    assert X2.shape == (20, 23) and np.array_equal(y2, y)


def test_bad_rows_are_reported(tmp_path):
    X, y = make_customers(5)
    path = write_csv(tmp_path / "c.csv", X, y)
    lines = path.read_text().splitlines()
    lines[2] = lines[2].replace(lines[2].split(",")[5], "150", 1)     # age 150 on line 3
    lines[3] = lines[3][:-1] + "x"                                    # not a number on line 4
    path.write_text("\n".join(lines) + "\n")
    ids, X2, _, errors = read_customers(path, config.FIELDS)
    assert len(ids) == 3 and errors[0].startswith("line 3: AGE") and errors[1].startswith("line 4")


def test_wrong_columns(tmp_path):
    (tmp_path / "x.csv").write_text("a,b\n1,2\n")
    with pytest.raises(DataError):
        read_customers(tmp_path / "x.csv", config.FIELDS)


def test_month_file_has_no_answer(tmp_path):
    X, _ = make_customers(4)
    ids, X2, y, errors = read_customers(write_csv(tmp_path / "m.csv", X), config.FIELDS, with_label=False)
    assert len(ids) == 4 and y.sum() == 0


def test_check_customer():
    fields = ["LIMIT_BAL", "AGE", "PAY_0", "BILL_AMT1", "PAY_AMT1"]
    assert check_customer([50000, 30, 2, -300, 0], fields) is None
    assert check_customer([50000, 30, 2, -300, -1], fields).startswith("PAY_AMT1")
    assert check_customer([50000, 30, 12, 0, 0], fields).startswith("PAY_0")
    assert check_customer([50000, 30.5 > 30, 0, 0, 0], fields).startswith("AGE")    # True is not a number


def test_unknown_codes_become_other():
    row = [0] * 23
    row[2], row[3] = 5, 3        # EDUCATION 5, MARRIAGE 3: not explained by the dataset
    cleaned = clean_codes(row, config.FIELDS)
    assert cleaned[2] == 0 and cleaned[3] == 0
    row[2], row[3] = 2, 1
    assert clean_codes(row, config.FIELDS)[2:4] == [2, 1]
