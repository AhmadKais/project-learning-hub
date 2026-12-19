# Stage 6b - Softmax, the network and the nested comparison

Build guide for this stage: [`04_build/stage_6b.md`](../04_build/stage_6b.md)

Run the tests of this stage from your project folder:

```bash
python -m pytest -v tests/test_nets.py tests/test_evaluation.py
```

Try every function yourself first. Open the solution only after you tried and ran the test.

## 6b.1 `softmax` in `ml/netfit.py`

Subtract the biggest score of each row, exp, divide by the row sum.

<details><summary>Solution</summary>

```python
def softmax(z):
    z = z - z.max(axis=1, keepdims=True)    # exp of a big number would overflow
    e = np.exp(z)
    return e / e.sum(axis=1, keepdims=True)
```

</details>

## 6b.2 `class_weights` in `ml/netfit.py`

n / (3 * count of each grade): a mistake on a rare grade costs more.

<details><summary>Solution</summary>

```python
def class_weights(y, classes=3):
    counts = np.bincount(y, minlength=classes)
    return len(y) / (classes * np.maximum(counts, 1))   # a mistake on a rare grade costs more
```

</details>

## 6b.3 `weighted_ce` in `ml/netfit.py`

The mean of cw[y] * -log(the probability of the right grade + 1e-12).

<details><summary>Solution</summary>

```python
def weighted_ce(P, y, cw):
    return float(np.mean(cw[y] * -np.log(P[np.arange(len(y)), y] + 1e-12)))
```

</details>

## 6b.4 `output_grad` in `ml/netfit.py`

P - Y (subtract 1 at the right grade), times cw[y] for each row, divided by n.

<details><summary>Solution</summary>

```python
def output_grad(P, y, cw):
    """d loss / d scores for softmax + weighted cross-entropy: cw[y] * (P - Y) / n."""
    G = P.copy()
    G[np.arange(len(y)), y] -= 1
    return G * cw[y][:, None] / len(y)
```

</details>

## 6b.5 `sgd_step` in `ml/netfit.py`

For each parameter: v = momentum * v - lr * g; p += v (in place).

<details><summary>Solution</summary>

```python
def sgd_step(params, grads, velocity, lr, momentum):
    for p, g, v in zip(params, grads, velocity):
        v *= momentum
        v -= lr * g
        p += v
```

</details>

## 6b.6 `SoftmaxClassifier.backward` in `ml/softmax.py`

G = output_grad; dW = X.T @ G; db = the column sums of G.

<details><summary>Solution</summary>

```python
def backward(self, P, y, cw):
    G = output_grad(P, y, cw)
    return [self.X.T @ G, G.sum(axis=0)]
```

</details>

## 6b.7 `NeuralNetClassifier.forward` in `ml/mlp.py`

A1 = X W1 + b1; H = ReLU(A1); in training with dropout: a random mask (keep with 1 - dropout, divided by 1 - dropout); softmax(H W2 + b2).

<details><summary>Solution</summary>

```python
def forward(self, X, train=False):
    self.X = X
    self.A1 = X @ self.W1 + self.b1
    self.H = np.maximum(self.A1, 0)                                  # ReLU
    self.mask = None
    if train and self.dropout > 0:
        self.mask = (self.rng.random(self.H.shape) >= self.dropout) / (1 - self.dropout)
        self.H = self.H * self.mask
    return softmax(self.H @ self.W2 + self.b2)
```

</details>

## 6b.8 `NeuralNetClassifier.backward` in `ml/mlp.py`

d2 = output_grad; dW2 = H.T d2; db2; dH = d2 W2.T (times the mask); dA1 = dH * (A1 > 0); dW1 = X.T dA1; db1. Return [dW1, db1, dW2, db2].

<details><summary>Solution</summary>

```python
def backward(self, P, y, cw):
    d2 = output_grad(P, y, cw)
    dW2, db2 = self.H.T @ d2, d2.sum(axis=0)
    dH = d2 @ self.W2.T
    if self.mask is not None:
        dH = dH * self.mask
    dA1 = dH * (self.A1 > 0)                                         # ReLU derivative
    return [self.X.T @ dA1, dA1.sum(axis=0), dW2, db2]
```

</details>

## 6b.9 `run_fold` in `ml/evaluation.py`

On the training rows only: tune k-NN, fit the chosen scaler, learn the weights, a z-score scaler for the others. Fit the 6 models, predict the test rows, time it; the best network from best_net. Return (out, extra).

<details><summary>Solution</summary>

```python
def run_fold(X, y, tr, te, cfg, seed):
    params, table = tune_knn(X[tr], y[tr], cfg, seed)
    k, p, alpha = params["k"], params["p"], params["alpha"]
    s = make_scaler(params["scaling"]).fit(X[tr])      # fitted on the training fold only
    A, B = s.transform(X[tr]), s.transform(X[te])
    w, _ = learn_weights(A, y[tr], k, p, alpha, cfg, seed=seed)
    z = make_scaler("zscore").fit(X[tr])
    Az, Bz = z.transform(X[tr]), z.transform(X[te])
    models = {"majority": (MajorityClassifier(), X[tr], X[te]),
              "centroid": (CentroidClassifier(), Az, Bz),
              "knn-unscaled": (KNNClassifier(k, p, alpha), X[tr], X[te]),
              "knn-uniform": (KNNClassifier(k, p, alpha), A, B),
              "knn-weighted": (KNNClassifier(k, p, alpha, w), A, B),
              "softmax": (SoftmaxClassifier(cfg, seed=seed), Az, Bz)}
    out = {}
    for name, (model, train_part, test_part) in models.items():
        model.fit(train_part, y[tr])
        t = time.perf_counter()
        pred = model.predict(test_part)
        out[name] = (pred, (time.perf_counter() - t) * 1000 / len(te))
    net = best_net(Az, y[tr], cfg, seed)
    t = time.perf_counter()
    out["mlp"] = (net.predict(Bz), (time.perf_counter() - t) * 1000 / len(te))
    extra = {**params, "weights": w.tolist(), "hidden": net.hidden, "lr": net.lr, "dropout": net.dropout,
             "table": table, "net_history": net.history, "net_best": net.best_epoch}
    return out, extra
```

</details>

[<- stage 6](stage_6.md) · [all stages](README.md) · [stage 7a ->](stage_7a.md)
