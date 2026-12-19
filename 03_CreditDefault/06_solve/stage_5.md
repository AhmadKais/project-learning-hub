# Stage 5 - The small network, fairness and the reasons

Build guide for this stage: [`04_build/stage_5.md`](../04_build/stage_5.md)

Run the tests of this stage from your project folder:

```bash
python -m pytest -v tests/test_network_fairness.py
```

Try every function yourself first. Open the solution only after you tried and ran the test.

## 5.1 `SmallMLP.forward` in `ml/models.py`

h = ReLU(X @ W1 + b1) (keep h for backward); p = sigmoid(h @ w2 + b2).

<details><summary>Solution</summary>

```python
def forward(self, X):
    self.h = np.maximum(0, X @ self.W1 + self.b1)
    return sigmoid(self.h @ self.w2 + self.b2)
```

</details>

## 5.2 `SmallMLP.backward` in `ml/models.py`

e = self.error(p, y); dh = outer(e, w2) * (h > 0). grads: W1 = X.T @ dh + lam W1, b1 = column sums of dh, w2 = h.T @ e + lam w2, b2 = sum of e.

<details><summary>Solution</summary>

```python
def backward(self, X, y):
    e = self.error(self.forward(X), y)
    dh = np.outer(e, self.w2) * (self.h > 0)
    self.grads = {"W1": X.T @ dh + self.lam * self.W1, "b1": dh.sum(axis=0),
                  "w2": self.h.T @ e + self.lam * self.w2, "b2": np.array(e.sum())}
```

</details>

## 5.3 `by_group` in `ml/fairness.py`

For every group: n, the real default rate, AUC, the share called, FPR = fp / (fp + tn), FNR = fn / (fn + tp) (0 when the bottom is 0).

<details><summary>Solution</summary>

```python
def by_group(y, p, groups, t):
    """For every group: how many, the real default rate, AUC, the share we call, and the two kinds of
    mistakes - payers we bother (false positive rate) and defaulters we miss (false negative rate)."""
    rows = []
    for g in sorted(set(groups)):
        inside = groups == g
        tp, fp, fn, tn = confusion(y[inside], p[inside], t)
        rows.append({"group": g, "n": int(inside.sum()), "rate": float(y[inside].mean()),
                     "auc": auc(y[inside], p[inside]), "called": (tp + fp) / inside.sum(),
                     "fpr": fp / (fp + tn) if fp + tn else 0.0, "fnr": fn / (fn + tp) if fn + tp else 0.0})
    return rows
```

</details>

## 5.4 `Explainer.reasons` in `ml/explainer.py`

raw features of the customer; x = (raw - mean) / std; contribution = w * x. The k biggest POSITIVE ones, skipping one-hot columns that are 0. Return them in words (words(name, customer, cfg, x > 0)).

<details><summary>Solution</summary>

```python
def reasons(self, customer, k=3):
    """The k features that push the risk UP the most (a one-hot that is 0 is never a reason)."""
    raw = self.pre.raw_features(np.array([[customer[f] for f in self.pre.fields]], dtype=float))[1][0]
    x = (raw - self.pre.mean) / self.pre.std
    c = self.w * x
    keep = [j for j in np.argsort(-c) if c[j] > 0 and ("=" not in self.pre.names[j] or raw[j] > 0)]
    return [words(self.pre.names[j], customer, self.cfg, x[j] > 0) for j in keep[:k]]
```

</details>

[<- stage 4](stage_4.md) · [all stages](README.md) · [stage 6a ->](stage_6a.md)
