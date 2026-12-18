# Stage 1 - Load the data and find the leak

Build guide for this stage: [`04_build/stage_1.md`](../04_build/stage_1.md)

Run the tests of this stage from your project folder:

```bash
python -m pytest -v tests/test_leak.py
```

Try every function yourself first. Open the solution only after you tried and ran the test.

## 1.1 `load_bookings` in `ml/dataset.py`

Read the CSV with pandas. Return two things: the table without the column is_canceled, and is_canceled as a numpy array of ints (0 = kept, 1 = cancelled).

<details><summary>Solution</summary>

```python
def load_bookings(path):
    df = pd.read_csv(path)
    y = df["is_canceled"].values.astype(int)
    return df.drop(columns=["is_canceled"]), y
```

</details>

## 1.2 `year_month` in `ml/dataset.py`

Every booking has a year (2016) and a month name ("March"). Turn them into one number, year*100 + month number (201603), so dates can be compared with < and >. Use the MONTHS list.

<details><summary>Solution</summary>

```python
def year_month(df):
    # 2016 and "March" -> 201603
    month = df["arrival_date_month"].map({m: i + 1 for i, m in enumerate(MONTHS)})
    return (df["arrival_date_year"] * 100 + month).values
```

</details>

## 1.3 `LeakCheck.column_score` in `ml/leak_check.py`

How well does ONE column alone guess the answer? For each value of the column find the cancel rate, guess "cancelled" when the rate is 0.5 or more, and return the accuracy of these guesses. Numeric columns with more than 30 different values are first cut into up to 20 groups of equal size (pd.qcut with duplicates="drop").

<details><summary>Solution</summary>

```python
def column_score(self, values, y):
    """Accuracy of guessing the usual answer for each value of one column."""
    v = pd.Series(values)
    if pd.api.types.is_numeric_dtype(v) and v.nunique() > 30:
        v = pd.qcut(v, 20, labels=False, duplicates="drop")
    v = v.astype(str)
    rate = pd.DataFrame({"v": v, "y": y}).groupby("v")["y"].mean()
    guess = (v.map(rate) >= 0.5).astype(int)
    return float((guess.values == y).mean())
```

</details>

## 1.4 `LeakCheck.scores` in `ml/leak_check.py`

Run column_score on every column. Return a list of (column, score) pairs, best score first.

<details><summary>Solution</summary>

```python
def scores(self, df, y):
    s = {c: self.column_score(df[c].values, y) for c in df.columns}
    return sorted(s.items(), key=lambda t: -t[1])
```

</details>

## 1.5 `LeakCheck.scan` in `ml/leak_check.py`

Return only the pairs from scores() whose score is above self.limit (0.98). These columns must be checked by hand: are they known when the booking is made?

<details><summary>Solution</summary>

```python
def scan(self, df, y):
    return [(c, s) for c, s in self.scores(df, y) if s > self.limit]
```

</details>

## 1.6 `drop_leaks` in `ml/leak_check.py`

Remove the AFTER_BOOKING columns (only the ones the table really has). They are written after the booking, so using them is cheating.

<details><summary>Solution</summary>

```python
def drop_leaks(df):
    return df.drop(columns=[c for c in AFTER_BOOKING if c in df.columns])
```

</details>

[all stages](README.md) · [stage 2 ->](stage_2.md)
