# Stage 1 - The data: read and check every customer

Build guide for this stage: [`04_build/stage_1.md`](../04_build/stage_1.md)

Run the tests of this stage from your project folder:

```bash
python -m pytest -v tests/test_loader.py
```

Try every function yourself first. Open the solution only after you tried and ran the test.

## 1.1 `check_customer` in `ml/loader.py`

Go over the values with their field names. A value that is not an int/float (a bool does not count), or outside range_of(name) -> "NAME = value is outside low..high". All good -> None.

<details><summary>Solution</summary>

```python
def check_customer(values, fields):
    """None if every value is a number in its range, else a message about the first bad one."""
    for name, v in zip(fields, values):
        low, high = range_of(name)
        if not isinstance(v, (int, float)) or isinstance(v, bool) or not low <= v <= high:
            return f"{name} = {v} is outside {low}..{high}"
    return None
```

</details>

## 1.2 `clean_codes` in `ml/loader.py`

EDUCATION that is not 1, 2 or 3 becomes 0; MARRIAGE that is not 1 or 2 becomes 0 ("other"). Return a new list.

<details><summary>Solution</summary>

```python
def clean_codes(row, fields):
    """EDUCATION 0, 4, 5, 6 and MARRIAGE 0, 3 are not explained by the dataset: all become 0 ('other')."""
    row = list(row)
    e, m = fields.index("EDUCATION"), fields.index("MARRIAGE")
    row[e] = row[e] if row[e] in (1, 2, 3) else 0
    row[m] = row[m] if row[m] in (1, 2) else 0
    return row
```

</details>

## 1.3 `read_customers` in `ml/loader.py`

The header must be ID + fields (+ DEFAULT when with_label) - else DataError. Every line: whole numbers, check_customer passes, DEFAULT is 0 or 1. A bad line -> "line N: why". A good one -> the id "C" + 5 digits, the cleaned row, y. Return (ids, X float array, y array, errors).

<details><summary>Solution</summary>

```python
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
```

</details>

[all stages](README.md) · [stage 2 ->](stage_2.md)
