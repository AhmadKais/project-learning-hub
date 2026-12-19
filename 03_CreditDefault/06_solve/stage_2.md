# Stage 2 - The features: signed log, one-hot, trend, scaling

Build guide for this stage: [`04_build/stage_2.md`](../04_build/stage_2.md)

Run the tests of this stage from your project folder:

```bash
python -m pytest -v tests/test_preprocessor.py
```

Try every function yourself first. Open the solution only after you tried and ran the test.

## 2.1 `signed_log` in `ml/preprocess.py`

sign(x) * log(1 + |x|) - with np.log1p.

<details><summary>Solution</summary>

```python
def signed_log(x):
    """sign(x) * log(1 + |x|): keeps credits (negative bills) negative and shrinks huge sums."""
    return np.sign(x) * np.log1p(np.abs(x))
```

</details>

## 2.2 `Preprocessor.raw_features` in `ml/preprocess.py`

In this order: signed log of every AMOUNT_COLS column; the 6 PAY columns as they are; one-hot of EDUCATION (1, 2, 3, then 0 = other). If sensitive: SEX=female, AGE, one-hot of MARRIAGE (1, 2, 0). If trend: PAY_0 minus the mean of the 5 older months, how many of the 6 months are late (> 0), BILL_AMT1 / LIMIT_BAL. Return (names, columns).

<details><summary>Solution</summary>

```python
def raw_features(self, X):
    """Every customer as (names, columns) before scaling."""
    cfg, cols, names = self.cfg, [], []
    for name in cfg.AMOUNT_COLS:
        cols.append(signed_log(self.col(X, name)))
        names.append(name)
    for name in cfg.PAY_COLS:
        cols.append(self.col(X, name))
        names.append(name)
    for code, word in list(cfg.EDUCATION.items()) + [(0, "other")]:
        cols.append((self.col(X, "EDUCATION") == code).astype(float))
        names.append(f"EDUCATION={word}")
    if self.sensitive:
        cols += [self.col(X, "SEX") == 2, self.col(X, "AGE")]
        names += ["SEX=female", "AGE"]
        for code, word in list(cfg.MARRIAGE.items()) + [(0, "other")]:
            cols.append(self.col(X, "MARRIAGE") == code)
            names.append(f"MARRIAGE={word}")
    if self.trend:
        pay = np.column_stack([self.col(X, c) for c in cfg.PAY_COLS])
        limit = np.maximum(self.col(X, "LIMIT_BAL"), 1)
        cols += [pay[:, 0] - pay[:, 1:].mean(axis=1), (pay > 0).sum(axis=1), self.col(X, "BILL_AMT1") / limit]
        names += ["delay_trend", "months_late", "bill_to_limit"]
    return names, np.column_stack(cols).astype(float)
```

</details>

## 2.3 `Preprocessor.fit` in `ml/preprocess.py`

names and features of the TRAINING rows; keep their mean and std (a std of 0 becomes 1).

<details><summary>Solution</summary>

```python
def fit(self, X):
    """The mean and the std come from the training customers ONLY."""
    self.names, F = self.raw_features(X)
    self.mean, self.std = F.mean(axis=0), F.std(axis=0)
    self.std[self.std == 0] = 1.0
    return self
```

</details>

## 2.4 `Preprocessor.transform` in `ml/preprocess.py`

(raw features - mean) / std.

<details><summary>Solution</summary>

```python
def transform(self, X):
    return (self.raw_features(X)[1] - self.mean) / self.std
```

</details>

## 2.5 `split` in `ml/preprocess.py`

Shuffle 0..n-1 once with the seed; the first 70% train, the next 15% validation, the rest test. Each part sorted.

<details><summary>Solution</summary>

```python
def split(n, parts, seed):
    """Shuffle the row numbers once and cut them 70 / 15 / 15."""
    rows = np.random.default_rng(seed).permutation(n)
    a, b = int(parts[0] * n), int((parts[0] + parts[1]) * n)
    return np.sort(rows[:a]), np.sort(rows[a:b]), np.sort(rows[b:])
```

</details>

[<- stage 1](stage_1.md) · [all stages](README.md) · [stage 3 ->](stage_3.md)
