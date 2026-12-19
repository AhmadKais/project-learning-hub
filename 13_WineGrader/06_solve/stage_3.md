# Stage 3 - Scaling, distance and the linear search

Build guide for this stage: [`04_build/stage_3.md`](../04_build/stage_3.md)

Run the tests of this stage from your project folder:

```bash
python -m pytest -v tests/test_scaling_distance.py
```

Try every function yourself first. Open the solution only after you tried and ran the test.

## 3.1 `StandardScaler.fit` in `ml/scaler.py`

a = the mean of every column, b = the std of every column; a std of 0 becomes 1. Return self.

<details><summary>Solution</summary>

```python
def fit(self, X):
    self.a = X.mean(axis=0)
    self.b = X.std(axis=0)
    self.b[self.b == 0] = 1  # a constant column
    return self
```

</details>

## 3.2 `StandardScaler.transform` in `ml/scaler.py`

(X - a) / b.

<details><summary>Solution</summary>

```python
def transform(self, X):
    return (X - self.a) / self.b
```

</details>

## 3.3 `StandardScaler.inverse` in `ml/scaler.py`

X * b + a - back to lab units, to show the neighbours.

<details><summary>Solution</summary>

```python
def inverse(self, X):
    return X * self.b + self.a
```

</details>

## 3.4 `MinMaxScaler.fit` in `ml/scaler.py`

a = the column minimum, b = max - min (0 becomes 1). transform is the same as the parent's.

<details><summary>Solution</summary>

```python
def fit(self, X):
    self.a = X.min(axis=0)
    self.b = X.max(axis=0) - self.a
    self.b[self.b == 0] = 1
    return self
```

</details>

## 3.5 `weighted_minkowski` in `ml/metrics.py`

(sum of w * |a - b| ** p) ** (1 / p).

<details><summary>Solution</summary>

```python
def weighted_minkowski(a, b, w, p):
    return float(np.sum(w * np.abs(a - b) ** p) ** (1 / p))
```

</details>

## 3.6 `powered` in `ml/metrics.py`

The p-th power of the distance from one wine a to every row of B: sum over columns of w * |B - a| ** p. No root.

<details><summary>Solution</summary>

```python
def powered(a, B, w, p):
    """The p-th power of the distance from one wine a to every row of B."""
    return (w * np.abs(B - a) ** p).sum(axis=1)
```

</details>

## 3.7 `powered_matrix` in `ml/metrics.py`

D[i, j] for every row of A and every row of B, built one feature at a time (skip a weight of 0).

<details><summary>Solution</summary>

```python
def powered_matrix(A, B, w, p):
    """D[i, j] = the p-th power of the distance from A[i] to B[j], one feature at a time."""
    D = np.zeros((len(A), len(B)))
    for i in range(A.shape[1]):
        if w[i] != 0:
            D += w[i] * np.abs(A[:, i, None] - B[None, :, i]) ** p
    return D
```

</details>

## 3.8 `LinearIndex.query` in `ml/index.py`

powered distance to every wine; count them in calcs and the query in queries; the k smallest with a STABLE sort (equal distances: the smaller row first). Return [(distance, row)].

<details><summary>Solution</summary>

```python
def query(self, v, k):
    d = powered(np.asarray(v, dtype=float), self.X, self.w, self.p)
    self.calcs += len(d)
    self.queries += 1
    order = np.argsort(d, kind="stable")[:k]
    return [(float(d[i]), int(i)) for i in order]
```

</details>

[<- stage 2](stage_2.md) · [all stages](README.md) · [stage 4 ->](stage_4.md)
