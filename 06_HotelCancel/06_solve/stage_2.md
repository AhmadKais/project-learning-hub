# Stage 2 - Features and the split by time

Build guide for this stage: [`04_build/stage_2.md`](../04_build/stage_2.md)

Run the tests of this stage from your project folder:

```bash
python -m pytest -v tests/test_time_split.py tests/test_encoder.py
```

Try every function yourself first. Open the solution only after you tried and ran the test.

## 2.1 `TimeSplit.indexes` in `ml/time_split.py`

Return three numpy arrays of row numbers: train = arrival before January 2017, validation = January to March 2017, test = April 2017 and later. Use year_month().

<details><summary>Solution</summary>

```python
def indexes(self, df):
    ym = year_month(df)
    train = np.where(ym < self.val_from)[0]
    val = np.where((ym >= self.val_from) & (ym < self.test_from))[0]
    test = np.where(ym >= self.test_from)[0]
    return train, val, test
```

</details>

## 2.2 `TimeSplit.split` in `ml/time_split.py`

Use indexes() and return [(train_table, train_y), (val_table, val_y), (test_table, test_y)]. Reset the index of every table so it starts at 0.

<details><summary>Solution</summary>

```python
def split(self, df, y):
    parts = []
    for idx in self.indexes(df):
        parts.append((df.iloc[idx].reset_index(drop=True), y[idx]))
    return parts
```

</details>

## 2.3 `random_indexes` in `ml/time_split.py`

Only for the comparison in the book: shuffle 0..n-1 with a fixed seed and cut it 70% / 15% / 15%.

<details><summary>Solution</summary>

```python
def random_indexes(n, seed=42):
    """Only to compare with the time split: 70/15/15 at random."""
    order = np.random.default_rng(seed).permutation(n)
    a, b = int(n * 0.7), int(n * 0.85)
    return order[:a], order[a:b], order[b:]
```

</details>

## 2.4 `Encoder.clean` in `ml/encoder.py`

Copy the table. Agent numbers become text ("9", and "0" when empty). Empty categories become "none". For country and agent: if fit() already ran, every value that is not in self.values becomes "other".

<details><summary>Solution</summary>

```python
def clean(self, df):
    df = df.copy()
    df["agent"] = df["agent"].fillna(0).astype(int).astype(str)
    for c in CATEGORIES:
        df[c] = df[c].fillna("none").astype(str)
    for c in GROUPED:
        known = self.values.get(c)
        if known is not None:
            df[c] = df[c].where(df[c].isin(known), "other")
    return df
```

</details>

## 2.5 `Encoder.fit` in `ml/encoder.py`

Learn everything from the TRAIN table only: for every category the list of its values (country and agent: values with fewer than min_count bookings become "other" first), then the mean and the std of every column of raw_matrix(). A std of 0 becomes 1.

<details><summary>Solution</summary>

```python
def fit(self, df):
    self.values = {}
    df = self.clean(df)
    for c in CATEGORIES:
        counts = df[c].value_counts()
        if c in GROUPED:
            keep = counts[counts >= self.min_count].index
            df[c] = df[c].where(df[c].isin(keep), "other")
            counts = df[c].value_counts()
        self.values[c] = sorted(counts.index)
    X = self.raw_matrix(df)
    self.mean = X.mean(axis=0)
    self.std = X.std(axis=0)
    self.std[self.std == 0] = 1.0
    return self
```

</details>

## 2.6 `Encoder.raw_matrix` in `ml/encoder.py`

Build the numbers before scaling: log(1 + x) of the NUMBERS columns (empty = 0, negative = 0), then one 0/1 column for every value of every category (one-hot). Return one numpy matrix.

<details><summary>Solution</summary>

```python
def raw_matrix(self, df):
    nums = np.log1p(df[NUMBERS].fillna(0).clip(lower=0).astype(float).values)
    cols = [nums]
    for c in CATEGORIES:
        v = df[c].values
        cols.append(np.column_stack([v == k for k in self.values[c]]).astype(float))
    return np.hstack(cols)
```

</details>

## 2.7 `Encoder.transform` in `ml/encoder.py`

Accept a table or one booking (a dict). Clean it, build raw_matrix and scale with the TRAIN mean and std: (x - mean) / std.

<details><summary>Solution</summary>

```python
def transform(self, df):
    if isinstance(df, dict):
        df = pd.DataFrame([df])
    X = self.raw_matrix(self.clean(df))
    return (X - self.mean) / self.std
```

</details>

## 2.8 `Encoder.feature_names` in `ml/encoder.py`

The name of every column of the matrix, in the same order: the NUMBERS names, then "category=value" for every one-hot column.

<details><summary>Solution</summary>

```python
def feature_names(self):
    names = list(NUMBERS)
    for c in CATEGORIES:
        names += [f"{c}={k}" for k in self.values[c]]
    return names
```

</details>

## 2.9 `Encoder.to_dict` in `ml/encoder.py`

Everything the server needs, as a dict that json can save (numpy arrays become lists).

<details><summary>Solution</summary>

```python
def to_dict(self):
    return {"min_count": self.min_count, "values": self.values,
            "mean": self.mean.tolist(), "std": self.std.tolist()}
```

</details>

## 2.10 `Encoder.from_dict` in `ml/encoder.py`

The opposite of to_dict: build an Encoder from the dict.

<details><summary>Solution</summary>

```python
@staticmethod
def from_dict(d):
    e = Encoder(d["min_count"])
    e.values = d["values"]
    e.mean = np.array(d["mean"])
    e.std = np.array(d["std"])
    return e
```

</details>

[<- stage 1](stage_1.md) · [all stages](README.md) · [stage 3 ->](stage_3.md)
