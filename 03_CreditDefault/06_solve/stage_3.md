# Stage 3 - Logistic regression from scratch

Build guide for this stage: [`04_build/stage_3.md`](../04_build/stage_3.md)

Run the tests of this stage from your project folder:

```bash
python -m pytest -v tests/test_logistic.py
```

Try every function yourself first. Open the solution only after you tried and ran the test.

## 3.1 `sigmoid` in `ml/models.py`

1 / (1 + e^-z), with z clipped to -30..30 so exp never overflows.

<details><summary>Solution</summary>

```python
def sigmoid(z):
    return 1.0 / (1.0 + np.exp(-np.clip(z, -30, 30)))
```

</details>

## 3.2 `Classifier.loss` in `ml/models.py`

The mean cross-entropy (the defaulters' part times pos_weight) (p clipped to 1e-12..1-1e-12) plus lam / 2 times the sum of the squared weights.

<details><summary>Solution</summary>

```python
def loss(self, X, y):
    p = np.clip(self.forward(X), 1e-12, 1 - 1e-12)
    ce = -np.mean(self.pos_weight * y * np.log(p) + (1 - y) * np.log(1 - p))
    return ce + self.lam / 2 * sum(np.sum(getattr(self, n) ** 2) for n in self.weights)
```

</details>

## 3.3 `Classifier.step` in `ml/models.py`

For every parameter: value -= lr * its gradient.

<details><summary>Solution</summary>

```python
def step(self, lr):
    for n in self.params:
        setattr(self, n, getattr(self, n) - lr * self.grads[n])
```

</details>

## 3.4 `LogisticGD.forward` in `ml/models.py`

sigmoid(X @ w + b).

<details><summary>Solution</summary>

```python
def forward(self, X):
    return sigmoid(X @ self.w + self.b)
```

</details>

## 3.5 `Classifier.error` in `ml/models.py`

(p - y) / n for every row, and for the defaulters times pos_weight: (p - y) * (1 + (pos_weight - 1) * y) / n.

<details><summary>Solution</summary>

```python
def error(self, p, y):
    """dLoss/dz for every row: (p - y) / n, times pos_weight for the defaulters."""
    return (p - y) * (1 + (self.pos_weight - 1) * y) / len(y)
```

</details>

## 3.6 `LogisticGD.backward` in `ml/models.py`

e = self.error(p, y). grads: w = X.T @ e + lam * w, b = the sum of e.

<details><summary>Solution</summary>

```python
def backward(self, X, y):
    e = self.error(self.forward(X), y)
    self.grads = {"w": X.T @ e + self.lam * self.w, "b": np.array(e.sum())}
```

</details>

## 3.7 `auc` in `ml/metrics.py`

Ranks: sort by p; equal p values share their average rank. AUC = (sum of the defaulters' ranks - n1 (n1 + 1) / 2) / (n1 * n0). Only one class -> 0.5.

<details><summary>Solution</summary>

```python
def auc(y, p):
    """The chance that a random defaulter gets a higher risk than a random payer (a tie counts half).
    With ranks (Mann-Whitney): sort by p; equal p values share their average rank."""
    y, p = np.asarray(y), np.asarray(p, dtype=float)
    n_pos, n_neg = int(np.sum(y == 1)), int(np.sum(y == 0))
    if n_pos == 0 or n_neg == 0:
        return 0.5
    order = np.argsort(p, kind="mergesort")
    sorted_p = p[order]
    ranks = np.empty(len(p))
    i = 0
    while i < len(p):
        j = i
        while j + 1 < len(p) and sorted_p[j + 1] == sorted_p[i]:
            j += 1
        ranks[order[i:j + 1]] = (i + j) / 2 + 1
        i = j + 1
    return float((ranks[y == 1].sum() - n_pos * (n_pos + 1) / 2) / (n_pos * n_neg))
```

</details>

## 3.8 `train` in `ml/trainer.py`

Every epoch: one step on everything (batch None) or on shuffled mini-batches. Then logs = train/val loss and AUC; give them to every callback; stop when one says stop. At the end let callbacks that can restore do it.

<details><summary>Solution</summary>

```python
def train(model, X, y, Xv, yv, lr, epochs, batch=None, callbacks=(), seed=0):
    rng = np.random.default_rng(seed)
    for epoch in range(1, epochs + 1):
        order = rng.permutation(len(y)) if batch else [np.arange(len(y))]
        chunks = [order[i:i + batch] for i in range(0, len(y), batch)] if batch else order
        for rows in chunks:
            model.backward(X[rows], y[rows])
            model.step(lr)
        logs = {"train_loss": model.loss(X, y), "val_loss": model.loss(Xv, yv),
                "train_auc": auc(y, model.predict_proba(X)), "val_auc": auc(yv, model.predict_proba(Xv))}
        for cb in callbacks:
            cb.on_epoch_end(epoch, logs, model)
        if any(cb.stop for cb in callbacks):
            break
    for cb in callbacks:
        if hasattr(cb, "restore"):
            cb.restore(model)
    return model
```

</details>

[<- stage 2](stage_2.md) · [all stages](README.md) · [stage 4 ->](stage_4.md)
