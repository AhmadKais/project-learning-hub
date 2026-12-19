# Stage 4 - Scores, the threshold by cost, callbacks and tuning

Build guide for this stage: [`04_build/stage_4.md`](../04_build/stage_4.md)

Run the tests of this stage from your project folder:

```bash
python -m pytest -v tests/test_threshold_callbacks.py
```

Try every function yourself first. Open the solution only after you tried and ran the test.

## 4.1 `confusion` in `ml/metrics.py`

Called = p >= t. Return (tp, fp, fn, tn).

<details><summary>Solution</summary>

```python
def confusion(y, p, t):
    """(tp, fp, fn, tn) when every customer with p >= t is called."""
    y, called = np.asarray(y), np.asarray(p) >= t
    return (int(np.sum(called & (y == 1))), int(np.sum(called & (y == 0))),
            int(np.sum(~called & (y == 1))), int(np.sum(~called & (y == 0))))
```

</details>

## 4.2 `precision_recall` in `ml/metrics.py`

tp / (tp + fp) and tp / (tp + fn); 0 when the bottom is 0.

<details><summary>Solution</summary>

```python
def precision_recall(y, p, t):
    tp, fp, fn, _ = confusion(y, p, t)
    return (tp / (tp + fp) if tp + fp else 0.0), (tp / (tp + fn) if tp + fn else 0.0)
```

</details>

## 4.3 `roc_curve` in `ml/metrics.py`

Sort by p from high to low; the running counts of defaulters and payers divided by their totals, with (0, 0) first.

<details><summary>Solution</summary>

```python
def roc_curve(y, p):
    """(false positive rate, true positive rate) for every threshold, from high to low."""
    y = np.asarray(y)
    order = np.argsort(-np.asarray(p), kind="mergesort")
    tps = np.cumsum(y[order] == 1)
    fps = np.cumsum(y[order] == 0)
    return np.r_[0, fps / max(fps[-1], 1)], np.r_[0, tps / max(tps[-1], 1)]
```

</details>

## 4.4 `ThresholdPicker.cost` in `ml/threshold.py`

Everyone with p >= t is called: (tp + fp) * call_cost + fn * miss_cost.

<details><summary>Solution</summary>

```python
def cost(self, y, p, t):
    """Everyone with p >= t gets a call; every defaulter without a call is a loss."""
    tp, fp, fn, _ = confusion(y, p, t)
    return (tp + fp) * self.call_cost + fn * self.miss_cost
```

</details>

## 4.5 `ThresholdPicker.pick` in `ml/threshold.py`

The cheapest threshold in the grid; on a tie the higher one (fewer calls).

<details><summary>Solution</summary>

```python
def pick(self, y, p):
    """The cheapest threshold; on a tie, the higher one (fewer calls)."""
    rows = self.table(y, p)
    best = min(c for _, c in rows)
    return max(t for t, c in rows if c == best)
```

</details>

## 4.6 `EarlyStopping.on_epoch_end` in `ml/callbacks.py`

A val_loss lower than best - min_delta: remember it, the epoch and a copy of the weights; wait = 0. Else wait + 1; stop when wait reaches patience.

<details><summary>Solution</summary>

```python
def on_epoch_end(self, epoch, logs, model):
    if logs["val_loss"] < self.best - self.min_delta:
        self.best, self.best_epoch, self.wait = logs["val_loss"], epoch, 0
        self.weights = model.get_params()
    else:
        self.wait += 1
        self.stop = self.wait >= self.patience
```

</details>

## 4.7 `grid_logistic` in `ml/tuning.py`

For every lr and lambda: fit_logistic, then the validation AUC. Return (the best row, all rows).

<details><summary>Solution</summary>

```python
def grid_logistic(Z, y, Zv, yv, cfg):
    rows = []
    for lr in cfg.LRS:
        for lam in cfg.LAMBDAS:
            model, epoch = fit_logistic(Z, y, Zv, yv, lr, lam, cfg)
            rows.append({"lr": lr, "lam": lam, "epoch": epoch, "val_auc": auc(yv, model.predict_proba(Zv))})
    return max(rows, key=lambda r: r["val_auc"]), rows
```

</details>

[<- stage 3](stage_3.md) · [all stages](README.md) · [stage 5 ->](stage_5.md)
