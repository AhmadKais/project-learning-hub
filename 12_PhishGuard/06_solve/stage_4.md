# Stage 4 - Logistic regression from scratch

Build guide for this stage: [`04_build/stage_4.md`](../04_build/stage_4.md)

Run the tests of this stage from your project folder:

```bash
python -m pytest -v tests/test_logistic.py
```

Try every function yourself first. Open the solution only after you tried and ran the test.

## 4.1 `sigmoid` in `phishguard/ml/logistic.py`

1 / (1 + e^-z). Clip z to [-30, 30] first so exp never overflows.

<details><summary>Solution</summary>

```python
def sigmoid(z):
    return 1.0 / (1.0 + np.exp(-np.clip(z, -30, 30)))
```

</details>

## 4.2 `LogisticRegression.predict_proba` in `phishguard/ml/logistic.py`

Forward: sigmoid(X @ w + b).

<details><summary>Solution</summary>

```python
def predict_proba(self, X):
    """Forward: p = sigmoid(X @ w + b)."""
    return sigmoid(X @ self.w + self.b)
```

</details>

## 4.3 `LogisticRegression.loss` in `phishguard/ml/logistic.py`

Mean log-loss (clip p to [1e-12, 1 - 1e-12]) plus reg / 2 * sum(w^2).

<details><summary>Solution</summary>

```python
def loss(self, X, y):
    """Log-loss plus the L2 penalty reg/2 * sum(w^2)."""
    p = np.clip(self.predict_proba(X), 1e-12, 1 - 1e-12)
    return float(-np.mean(y * np.log(p) + (1 - y) * np.log(1 - p)) + self.reg / 2 * np.sum(self.w ** 2))
```

</details>

## 4.4 `LogisticRegression.gradients` in `phishguard/ml/logistic.py`

err = p - y.  dw = X.T @ err / n + reg * w,  db = mean(err). Return (dw, db).

<details><summary>Solution</summary>

```python
def gradients(self, X, y):
    """Backward: dL/dw = X.T @ (p - y) / n + reg * w,  dL/db = mean(p - y)."""
    err = self.predict_proba(X) - y
    return X.T @ err / len(y) + self.reg * self.w, float(err.mean())
```

</details>

## 4.5 `LogisticRegression.update` in `phishguard/ml/logistic.py`

w = w - lr * dw,  b = b - lr * db.

<details><summary>Solution</summary>

```python
def update(self, dw, db):
    self.w -= self.lr * dw
    self.b -= self.lr * db
```

</details>

## 4.6 `LogisticRegression.train_epoch` in `phishguard/ml/logistic.py`

Shuffle the row numbers with self.rng; for every batch of `batch` rows compute the gradients and update.

<details><summary>Solution</summary>

```python
def train_epoch(self, X, y, batch=64):
    order = self.rng.permutation(len(y))
    for i in range(0, len(y), batch):
        idx = order[i:i + batch]
        self.update(*self.gradients(X[idx], y[idx]))
```

</details>

[<- stage 3](stage_3.md) · [all stages](README.md) · [stage 5 ->](stage_5.md)
