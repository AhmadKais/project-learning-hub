# Stage 4 - The neural network and the callbacks

Build guide for this stage: [`04_build/stage_4.md`](../04_build/stage_4.md)

Run the tests of this stage from your project folder:

```bash
python -m pytest -v tests/test_mlp.py
```

Try every function yourself first. Open the solution only after you tried and ran the test.

## 4.1 `MLP.forward` in `ml/models.py`

Hidden layer h = ReLU(X @ W1 + b1) (keep h in self.h for backward), output p = sigmoid(h @ w2 + b2).

<details><summary>Solution</summary>

```python
def forward(self, X):
    self.h = np.maximum(0, X @ self.W1 + self.b1)
    return sigmoid(self.h @ self.w2 + self.b2)
```

</details>

## 4.2 `MLP.backward` in `ml/models.py`

e = (p - y) / N. Output layer: gradient of w2 = h.T @ e (+ lam*w2), of b2 = sum of e. Back into the hidden layer: dh = outer(e, w2) * (h > 0). Then gradient of W1 = X.T @ dh (+ lam*W1), of b1 = sum of dh over the rows.

<details><summary>Solution</summary>

```python
def backward(self, X, y):
    e = (self.forward(X) - y) / len(y)
    dh = np.outer(e, self.w2) * (self.h > 0)
    self.grads = {"W1": X.T @ dh + self.lam * self.W1, "b1": dh.sum(axis=0),
                  "w2": self.h.T @ e + self.lam * self.w2, "b2": np.array(e.sum())}
```

</details>

## 4.3 `make_model` in `ml/models.py`

Return a LogisticGD when kind is "logistic", otherwise an MLP with the given hidden size.

<details><summary>Solution</summary>

```python
def make_model(kind, n_features, hidden=32, lam=1e-4):
    if kind == "logistic":
        return LogisticGD(n_features, lam)
    return MLP(n_features, hidden, lam)
```

</details>

## 4.4 `EarlyStopping.on_epoch_end` in `ml/callbacks.py`

If the monitored number (validation AUC) is the best so far, remember it, the epoch and a copy of the weights. If there was no new best for `patience` epochs, set trainer.stop = True.

<details><summary>Solution</summary>

```python
def on_epoch_end(self, trainer, epoch, logs):
    if logs[self.monitor] > self.best:
        self.best = logs[self.monitor]
        self.best_epoch = epoch
        self.best_params = trainer.model.get_params()
    elif epoch - self.best_epoch >= self.patience:
        trainer.stop = True
```

</details>

## 4.5 `EarlyStopping.restore` in `ml/callbacks.py`

Put the best weights back into the model (if there are any).

<details><summary>Solution</summary>

```python
def restore(self, model):
    if self.best_params is not None:
        model.set_params(self.best_params)
```

</details>

## 4.6 `HistoryLogger.on_epoch_end` in `ml/callbacks.py`

Add the numbers of the epoch, with the epoch number, to self.history.

<details><summary>Solution</summary>

```python
def on_epoch_end(self, trainer, epoch, logs):
    self.history.append(dict(logs, epoch=epoch))
```

</details>

[<- stage 3](stage_3.md) · [all stages](README.md) · [stage 5 ->](stage_5.md)
