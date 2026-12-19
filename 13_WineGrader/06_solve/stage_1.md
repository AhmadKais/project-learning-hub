# Stage 1 - The data: read, check, find the copies, the wines table

Build guide for this stage: [`04_build/stage_1.md`](../04_build/stage_1.md)

Run the tests of this stage from your project folder:

```bash
python -m pytest -v tests/test_loader.py tests/test_wine_db.py
```

Try every function yourself first. Open the solution only after you tried and ran the test.

## 1.1 `to_grade` in `ml/loader.py`

Quality 3-5 -> 0 (low), 6 -> 1 (medium), 7-9 -> 2 (high).

<details><summary>Solution</summary>

```python
def to_grade(quality):
    if quality <= 5:
        return 0
    return 1 if quality == 6 else 2
```

</details>

## 1.2 `check_row` in `ml/loader.py`

Go over the 12 values with their names; the first value outside its range in cfg.RANGES -> return a message "name = value is outside low..high". All good -> None.

<details><summary>Solution</summary>

```python
def check_row(values, cfg):
    for name, v in zip(cfg.FEATURES, values):
        low, high = cfg.RANGES[name]
        if not low <= v <= high:
            return f"{name} = {v} is outside {low}..{high}"
    return None
```

</details>

## 1.3 `read_csv` in `ml/loader.py`

Refuse a file bigger than cfg.MAX_FILE and a header that is not the 12 UCI columns (DataError). For every other line: 12 columns, all numbers, the 11 values + is_red pass check_row, quality 0..10. A good line -> (12 values, quality); a bad one -> a message "line N: why". Return (rows, errors).

<details><summary>Solution</summary>

```python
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
```

</details>

## 1.4 `find_duplicates` in `ml/loader.py`

Walk over the rows. Remember the first row of every (values + quality). dup_of[i] = the row number of the first copy, or -1 if row i is the first.

<details><summary>Solution</summary>

```python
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
```

</details>

## 1.5 `Database.write_many` in `data_access/db.py`

Run the same SQL for many rows inside ONE transaction (with the lock and `with self.conn`). Return the list of lastrowid.

<details><summary>Solution</summary>

```python
def write_many(self, sql, rows):
    """Many rows in ONE transaction: one commit instead of thousands."""
    with self.lock, self.conn:
        return [self.conn.execute(sql, r).lastrowid for r in rows]
```

</details>

## 1.6 `WineRepository.add_many` in `data_access/wine_repository.py`

Insert every wine (12 values, quality, grade name, source, approved 1, flagged 0) with write_many and get their ids. Then set dup_of: for every row i with dup_of[i] >= 0, UPDATE dup_of = ids[dup_of[i]] for ids[i]. Return the ids.

<details><summary>Solution</summary>

```python
def add_many(self, X, quality, dup_of, source="uci"):
    rows = [[float(v) for v in x] + [int(q), grade_name(q), source, 1, 0] for x, q in zip(X, quality)]
    ids = self.db.write_many(INSERT, rows)
    links = [(ids[d], ids[i]) for i, d in enumerate(dup_of) if d >= 0]
    self.db.write_many("UPDATE wines SET dup_of = ? WHERE id = ?", links)
    return ids
```

</details>

## 1.7 `WineRepository.training_set` in `data_access/wine_repository.py`

Only wines with dup_of IS NULL and approved = 1, ordered by id. Return ids (array), X (n x 12 in FEATURE_COLUMNS order) and y (0/1/2 from the quality).

<details><summary>Solution</summary>

```python
def training_set(self):
    """Every wine that may be learned from: not a copy, and approved."""
    rows = self.db.read(f"SELECT id, {COLS}, quality FROM wines "
                        "WHERE dup_of IS NULL AND approved = 1 ORDER BY id")
    ids = np.array([r["id"] for r in rows], dtype=int)
    X = np.array([[r[c] for c in FEATURE_COLUMNS] for r in rows], dtype=float).reshape(-1, 12)
    y = np.array([GRADES.index(grade_name(r["quality"])) for r in rows], dtype=int)
    return ids, X, y
```

</details>

[all stages](README.md) · [stage 2 ->](stage_2.md)
