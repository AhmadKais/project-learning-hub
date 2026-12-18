# Stage 5 - Logistic regression from scratch, callbacks and metrics

Build guide for this stage: [`04_build/stage_5.md`](../04_build/stage_5.md)

Run the tests of this stage from your project folder:

```bash
python -m pytest -v tests/test_metrics.py tests/test_logreg.py
```

Try every function yourself first. Open the solution only after you tried and ran the test.

## 5.1 `confusion` in `model/metrics.py`

Count tp, fp, fn, tn when every p >= t is called spam.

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

## 5.2 `precision_recall` in `model/metrics.py`

precision = tp / (tp + fp) (1.0 when nothing is called spam), recall = tp / (tp + fn).

<details><summary>Solution</summary>

```python
def precision_recall(y, p, t=0.5):
    tp, fp, fn, tn = confusion(y, p, t)
    precision = tp / (tp + fp) if tp + fp else 1.0
    recall = tp / (tp + fn) if tp + fn else 0.0
    return precision, recall
```

</details>

## 5.3 `auc` in `model/metrics.py`

The chance that a random spam gets a higher p than a random ham. Rank all p (pandas rank gives ties the mean rank), then (sum of the spam ranks - n1(n1+1)/2) / (n1 * n0).

<details><summary>Solution</summary>

```python
def auc(y, p):
    ranks = pd.Series(p).rank().values
    pos = y == 1
    n1, n0 = pos.sum(), (~pos).sum()
    if n1 == 0 or n0 == 0:
        return 0.5
    return float((ranks[pos].sum() - n1 * (n1 + 1) / 2) / (n1 * n0))
```

</details>

## 5.4 `LogRegClassifier.forward` in `model/logreg.py`

p = sigmoid(X @ w + b) for every row.

<details><summary>Solution</summary>

```python
def forward(self, X):
    return sigmoid(np.asarray(X @ self.w).ravel() + self.b)
```

</details>

## 5.5 `LogRegClassifier.loss` in `model/logreg.py`

Mean cross-entropy (clip p to [1e-12, 1 - 1e-12]) plus lam * sum(w^2).

<details><summary>Solution</summary>

```python
def loss(self, X, y):
    p = np.clip(self.forward(X), 1e-12, 1 - 1e-12)
    return float(-np.mean(y * np.log(p) + (1 - y) * np.log(1 - p)) + self.lam * np.sum(self.w ** 2))
```

</details>

## 5.6 `LogRegClassifier.backward` in `model/logreg.py`

g = (p - y) / n.  dw = X.T @ g + 2 * lam * w,  db = sum of g. Save them in self.dw and self.db.

<details><summary>Solution</summary>

```python
def backward(self, X, y):
    g = (self.forward(X) - y) / len(y)
    self.dw = np.asarray(X.T @ g).ravel() + 2 * self.lam * self.w
    self.db = float(g.sum())
```

</details>

## 5.7 `LogRegClassifier.step` in `model/logreg.py`

w = w - lr * dw,  b = b - lr * db.

<details><summary>Solution</summary>

```python
def step(self):
    self.w -= self.lr * self.dw
    self.b -= self.lr * self.db
```

</details>

## 5.8 `LogRegClassifier.fit` in `model/logreg.py`

Start from zeros. Every epoch: shuffle the rows, and for every batch of self.batch rows call backward and step. After the epoch build logs (train_loss, and with a validation part val_loss and val_auc), call on_epoch_end of every callback, and stop when self.stop is True. At the end call on_train_end of every callback.

<details><summary>Solution</summary>

```python
def fit(self, X, y, X_val=None, y_val=None, callbacks=()):
    self.w = np.zeros(X.shape[1])
    self.b = 0.0
    self.stop = False
    for epoch in range(1, self.epochs + 1):
        order = self.rng.permutation(len(y))
        for i in range(0, len(y), self.batch):
            idx = order[i:i + self.batch]
            self.backward(X[idx], y[idx])
            self.step()
        logs = {"train_loss": self.loss(X, y)}
        if X_val is not None:
            logs["val_loss"] = self.loss(X_val, y_val)
            logs["val_auc"] = auc(y_val, self.forward(X_val))
        for cb in callbacks:
            cb.on_epoch_end(self, epoch, logs)
        if self.stop:
            break
    for cb in callbacks:
        cb.on_train_end(self)
    return self
```

</details>

## 5.9 `Checkpoint.on_epoch_end` in `model/callbacks.py`

When val_loss is the best so far, remember it, the epoch, and a COPY of w and b.

<details><summary>Solution</summary>

```python
def on_epoch_end(self, model, epoch, logs):
    if logs["val_loss"] < self.best:
        self.best = logs["val_loss"]
        self.best_epoch = epoch
        self.saved = (model.w.copy(), model.b)
```

</details>

## 5.10 `EarlyStopping.on_epoch_end` in `model/callbacks.py`

When val_loss is better than the best, reset the wait; otherwise wait += 1, and after patience bad epochs set model.stop = True.

<details><summary>Solution</summary>

```python
def on_epoch_end(self, model, epoch, logs):
    if logs["val_loss"] < self.best:
        self.best = logs["val_loss"]
        self.wait = 0
    else:
        self.wait += 1
        if self.wait >= self.patience:
            model.stop = True
```

</details>

[<- stage 4](stage_4.md) · [all stages](README.md) · [stage 6 ->](stage_6.md)
