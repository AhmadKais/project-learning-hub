# Stage 3 - Logistic regression from scratch

Build guide for this stage: [`04_build/stage_3.md`](../04_build/stage_3.md)

Run the tests of this stage from your project folder:

```bash
python -m pytest -v tests/test_metrics.py tests/test_logistic.py
```

Try every function yourself first. Open the solution only after you tried and ran the test.

## 3.1 `sigmoid` in `ml/models.py`

1 / (1 + e^-z). Clip z to [-30, 30] first so exp() never overflows.

<details><summary>Solution</summary>

```python
def sigmoid(z):
    return 1.0 / (1.0 + np.exp(-np.clip(z, -30, 30)))
```

</details>

## 3.2 `Model.step` in `ml/models.py`

Gradient descent: for every name in self.params do  param = param - lr * gradient. The gradients are in self.grads (backward() fills it).

<details><summary>Solution</summary>

```python
def step(self, lr):
    for name in self.params:
        setattr(self, name, getattr(self, name) - lr * self.grads[name])
```

</details>

## 3.3 `Model.loss` in `ml/models.py`

Cross-entropy (mean of -[y log p + (1-y) log(1-p)], clip p away from 0 and 1) plus the L2 penalty lam/2 * sum of the squares of the weights in self.weights.

<details><summary>Solution</summary>

```python
def loss(self, X, y):
    p = np.clip(self.forward(X), 1e-12, 1 - 1e-12)
    ce = -np.mean(y * np.log(p) + (1 - y) * np.log(1 - p))
    return ce + self.lam / 2 * sum(np.sum(getattr(self, n) ** 2) for n in self.weights)
```

</details>

## 3.4 `Model.get_params` in `ml/models.py`

Return a dict {name: numpy array copy} for every name in self.params.

<details><summary>Solution</summary>

```python
def get_params(self):
    return {n: np.array(getattr(self, n), dtype=float) for n in self.params}
```

</details>

## 3.5 `Model.set_params` in `ml/models.py`

Put the arrays of the dict back into the model.

<details><summary>Solution</summary>

```python
def set_params(self, d):
    for n in self.params:
        setattr(self, n, np.array(d[n], dtype=float))
```

</details>

## 3.6 `LogisticGD.forward` in `ml/models.py`

p = sigmoid(X @ w + b).

<details><summary>Solution</summary>

```python
def forward(self, X):
    return sigmoid(X @ self.w + self.b)
```

</details>

## 3.7 `LogisticGD.backward` in `ml/models.py`

e = (p - y) / N. Then the gradient of w is X.T @ e + lam * w and the gradient of b is the sum of e. Save them in self.grads.

<details><summary>Solution</summary>

```python
def backward(self, X, y):
    e = (self.forward(X) - y) / len(y)
    self.grads = {"w": X.T @ e + self.lam * self.w, "b": np.array(e.sum())}
```

</details>

## 3.8 `auc` in `ml/evaluator.py`

The chance that a random cancelled booking gets a higher score than a random kept one. Use ranks: give every score its rank (ties get the average rank), then AUC = (sum of the ranks of the positives - n1(n1+1)/2) / (n1 * n0). Return 0.5 if one class is missing.

<details><summary>Solution</summary>

```python
def auc(y, p):
    # chance that a random cancelled booking gets a higher score than a kept one
    ranks = pd.Series(p).rank().values
    pos = y == 1
    n1, n0 = pos.sum(), (~pos).sum()
    if n1 == 0 or n0 == 0:
        return 0.5
    return float((ranks[pos].sum() - n1 * (n1 + 1) / 2) / (n1 * n0))
```

</details>

## 3.9 `confusion` in `ml/evaluator.py`

With threshold t a booking is "will cancel" when p >= t. Count and return (TP, FP, FN, TN).

<details><summary>Solution</summary>

```python
def confusion(y, p, t=0.5):
    pred = p >= t
    tp = int((pred & (y == 1)).sum())
    fp = int((pred & (y == 0)).sum())
    fn = int((~pred & (y == 1)).sum())
    tn = int((~pred & (y == 0)).sum())
    return tp, fp, fn, tn
```

</details>

## 3.10 `metrics` in `ml/evaluator.py`

From the confusion counts: accuracy, precision, recall and F1 (0 when dividing by zero), plus auc. Return a dict.

<details><summary>Solution</summary>

```python
def metrics(y, p, t=0.5):
    tp, fp, fn, tn = confusion(y, p, t)
    precision = tp / (tp + fp) if tp + fp else 0.0
    recall = tp / (tp + fn) if tp + fn else 0.0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    return {"acc": (tp + tn) / len(y), "precision": precision, "recall": recall,
            "f1": f1, "auc": auc(y, p)}
```

</details>

## 3.11 `Trainer.run_epoch` in `ml/trainer.py`

One pass over the data in a random order, batch by batch: backward() on the batch, then step(lr).

<details><summary>Solution</summary>

```python
def run_epoch(self, X, y):
    order = self.rng.permutation(len(y))
    for i in range(0, len(y), self.batch):
        idx = order[i:i + self.batch]
        self.model.backward(X[idx], y[idx])
        self.model.step(self.lr)
```

</details>

## 3.12 `Trainer.fit` in `ml/trainer.py`

For every epoch: run_epoch, then compute train_loss, val_loss, val_auc and val_f1, and give them to every callback. Stop when a callback sets self.stop. At the end let every callback that has restore() put the best weights back.

<details><summary>Solution</summary>

```python
def fit(self, X, y, Xv, yv):
    self.stop = False
    for epoch in range(1, self.epochs + 1):
        self.run_epoch(X, y)
        pv = self.model.predict_proba(Xv)
        logs = {"train_loss": self.model.loss(X, y), "val_loss": self.model.loss(Xv, yv),
                "val_auc": auc(yv, pv), "val_f1": metrics(yv, pv)["f1"]}
        for cb in self.callbacks:
            cb.on_epoch_end(self, epoch, logs)
        if self.stop:
            break
    for cb in self.callbacks:
        if hasattr(cb, "restore"):
            cb.restore(self.model)
    return self.model
```

</details>

[<- stage 2](stage_2.md) · [all stages](README.md) · [stage 4 ->](stage_4.md)
