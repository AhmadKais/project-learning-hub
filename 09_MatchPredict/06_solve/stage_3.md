# Stage 3 - Softmax regression with gradient descent

Build guide for this stage: [`04_build/stage_3.md`](../04_build/stage_3.md)

Run the tests of this stage from your project folder:

```bash
python -m pytest -v tests/test_softmax.py
```

Try every function yourself first. Open the solution only after you tried and ran the test.

## 3.1 `features` in `ml/softmax.py`

Two columns: d / 400 and |d| / 400.

<details><summary>Solution</summary>

```python
def features(d):
    """The input of the classifier: the rating gap, and its size (close games end in draws more)."""
    d = np.asarray(d, dtype=float)
    return np.column_stack([d / 400, np.abs(d) / 400])
```

</details>

## 3.2 `softmax` in `ml/softmax.py`

Subtract the row maximum first (so exp never overflows), exp, divide by the row sum.

<details><summary>Solution</summary>

```python
def softmax(z):
    z = z - z.max(axis=1, keepdims=True)
    e = np.exp(z)
    return e / e.sum(axis=1, keepdims=True)
```

</details>

## 3.3 `SoftmaxGD.loss` in `ml/softmax.py`

The mean of -ln p[true class] (+1e-12 inside the log).

<details><summary>Solution</summary>

```python
def loss(self, Z, y):
    p = self.forward(Z)
    return float(-np.mean(np.log(p[np.arange(len(y)), y] + 1e-12)))
```

</details>

## 3.4 `SoftmaxGD.backward` in `ml/softmax.py`

g = p - onehot(y), divided by n. dW = Z.T @ g, db = the column sums of g.

<details><summary>Solution</summary>

```python
def backward(self, Z, y):
    g = self.forward(Z)
    g[np.arange(len(y)), y] -= 1          # p - onehot
    g /= len(y)
    return Z.T @ g, g.sum(axis=0)
```

</details>

## 3.5 `SoftmaxGD.step` in `ml/softmax.py`

W -= lr * dW, b -= lr * db.

<details><summary>Solution</summary>

```python
def step(self, dW, db):
    self.W -= self.lr * dW
    self.b -= self.lr * db
```

</details>

## 3.6 `SoftmaxGD.fit` in `ml/softmax.py`

Every epoch: one step on the whole training set, then logs = train_loss and val_loss; give them to every callback; stop when one says stop. At the end let the callbacks that can `restore` do it.

<details><summary>Solution</summary>

```python
def fit(self, Z, y, Zv, yv, epochs, callbacks=()):
    for epoch in range(1, epochs + 1):
        self.step(*self.backward(Z, y))
        logs = {"train_loss": self.loss(Z, y), "val_loss": self.loss(Zv, yv)}
        for cb in callbacks:
            cb.on_epoch_end(epoch, logs, self)
        if any(cb.stop for cb in callbacks):
            break
    for cb in callbacks:
        if hasattr(cb, "restore"):
            cb.restore(self)
    return self
```

</details>

## 3.7 `EarlyStopping.on_epoch_end` in `ml/callbacks.py`

A val_loss lower than best - min_delta: remember it, its epoch and a copy of the weights; wait = 0. Otherwise wait + 1, and stop when wait reaches patience.

<details><summary>Solution</summary>

```python
def on_epoch_end(self, epoch, logs, model):
    if logs["val_loss"] < self.best - self.min_delta:
        self.best, self.best_epoch, self.wait = logs["val_loss"], epoch, 0
        self.weights = model.get_weights()
    else:
        self.wait += 1
        self.stop = self.wait >= self.patience
```

</details>

[<- stage 2](stage_2.md) · [all stages](README.md) · [stage 4 ->](stage_4.md)
