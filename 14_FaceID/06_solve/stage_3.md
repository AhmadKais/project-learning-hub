# Stage 3 - Softmax, the gradient and the callbacks

Build guide for this stage: [`04_build/stage_3.md`](../04_build/stage_3.md)

Run the tests of this stage from your project folder:

```bash
python -m pytest -v tests/test_softmax.py tests/test_callbacks.py
```

Try every function yourself first. Open the solution only after you tried and ran the test.

## 3.1 `softmax` in `ml/softmax.py`

Subtract the biggest score of each row first (so exp never overflows), then exp and divide by the row sum.

<details><summary>Solution</summary>

```python
def softmax(z):
    z = z - z.max(axis=1, keepdims=True)  # so exp never overflows
    e = np.exp(z)
    return e / e.sum(axis=1, keepdims=True)
```

</details>

## 3.2 `SoftmaxClassifier.forward` in `ml/softmax.py`

softmax(Z @ W + b).

<details><summary>Solution</summary>

```python
def forward(self, Z):
    return softmax(Z @ self.W + self.b)
```

</details>

## 3.3 `SoftmaxClassifier.cross_entropy` in `ml/softmax.py`

-mean of log(the probability given to the right person). Add 1e-12 inside the log.

<details><summary>Solution</summary>

```python
def cross_entropy(self, Z, y):
    p = self.forward(Z)
    return -np.log(p[np.arange(len(y)), y] + 1e-12).mean()
```

</details>

## 3.4 `SoftmaxClassifier.loss` in `ml/softmax.py`

cross_entropy + lam / 2 * sum(W squared).

<details><summary>Solution</summary>

```python
def loss(self, Z, y):
    return self.cross_entropy(Z, y) + self.lam / 2 * (self.W ** 2).sum()
```

</details>

## 3.5 `SoftmaxClassifier.backward` in `ml/softmax.py`

g = forward(Z); subtract 1 at the right person of every row; divide by N. dW = Z.T @ g + lam * W, db = the column sums of g.

<details><summary>Solution</summary>

```python
def backward(self, Z, y):
    g = self.forward(Z)
    g[np.arange(len(y)), y] -= 1
    g /= len(y)
    return Z.T @ g + self.lam * self.W, g.sum(axis=0)
```

</details>

## 3.6 `SoftmaxClassifier.step` in `ml/softmax.py`

W -= lr * dW, b -= lr * db.

<details><summary>Solution</summary>

```python
def step(self, dW, db):
    self.W -= self.lr * dW
    self.b -= self.lr * db
```

</details>

## 3.7 `SoftmaxClassifier.train_epoch` in `ml/softmax.py`

Shuffle the rows; for every batch of `batch` rows: backward, then step.

<details><summary>Solution</summary>

```python
def train_epoch(self, Z, y):
    order = self.rng.permutation(len(y))
    for start in range(0, len(y), self.batch):
        rows = order[start:start + self.batch]
        self.step(*self.backward(Z[rows], y[rows]))
```

</details>

## 3.8 `NearestNeighbour.predict_proba` in `ml/nearest.py`

For every row: the training photo with the smallest distance; probability 1 for its person, 0 for the rest.

<details><summary>Solution</summary>

```python
def predict_proba(self, Z):
    nearest = self.distances(Z).argmin(axis=1)
    p = np.zeros((len(Z), self.n_classes))
    p[np.arange(len(Z)), self.y[nearest]] = 1.0
    return p
```

</details>

## 3.9 `EarlyStopping.on_epoch_end` in `ml/callbacks.py`

A smaller val_loss than ever: remember it, the epoch and a copy of the weights. Otherwise, after `patience` epochs without a better one: stop = True.

<details><summary>Solution</summary>

```python
def on_epoch_end(self, epoch, logs, model):
    if self.best_loss is None or logs["val_loss"] < self.best_loss:
        self.best_loss = logs["val_loss"]
        self.best_epoch = epoch
        self.best_weights = model.get_weights()
    elif epoch - self.best_epoch >= self.patience:
        self.stop = True
```

</details>

## 3.10 `EarlyStopping.on_train_end` in `ml/callbacks.py`

Put the best weights back into the model.

<details><summary>Solution</summary>

```python
def on_train_end(self, model):
    if self.best_weights is not None:
        model.set_weights(self.best_weights)
```

</details>

## 3.11 `Trainer.fit` in `ml/trainer.py`

Start the model if it has no W. Every epoch: train_epoch, then logs = epoch, train_loss, val_loss, val_acc; add to the history; tell every callback; stop when one of them says stop. At the end on_train_end for all. Return the history.

<details><summary>Solution</summary>

```python
def fit(self, Z, y, Zv, yv):
    """Train and return the history: one dict per epoch."""
    if self.model.W is None:
        self.model.start(Z.shape[1])
    history = []
    for epoch in range(1, self.epochs + 1):
        self.model.train_epoch(Z, y)
        logs = {"epoch": epoch,
                "train_loss": self.model.loss(Z, y),
                "val_loss": self.model.loss(Zv, yv),
                "val_acc": (self.model.predict(Zv) == yv).mean()}
        history.append(logs)
        for cb in self.callbacks:
            cb.on_epoch_end(epoch, logs, self.model)
        if any(cb.stop for cb in self.callbacks):
            break
    for cb in self.callbacks:
        cb.on_train_end(self.model)
    return history
```

</details>

[<- stage 2](stage_2.md) · [all stages](README.md) · [stage 4 ->](stage_4.md)
