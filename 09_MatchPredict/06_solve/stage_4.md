# Stage 4 - Baselines, scores, calibration and tuning

Build guide for this stage: [`04_build/stage_4.md`](../04_build/stage_4.md)

Run the tests of this stage from your project folder:

```bash
python -m pytest -v tests/test_models_evaluator.py
```

Try every function yourself first. Open the solution only after you tried and ran the test.

## 4.1 `FrequencyModel.fit` in `ml/models.py`

shares = how often each outcome happened in y (np.bincount / n).

<details><summary>Solution</summary>

```python
def fit(self, d, y, dv=None, yv=None):
    self.shares = np.bincount(y, minlength=3) / len(y)
    return self
```

</details>

## 4.2 `EloDrawModel.predict_proba` in `ml/models.py`

draw = the training share of draws. Every row: [E (1 - draw), draw, (1 - E)(1 - draw)] with E = expected(d).

<details><summary>Solution</summary>

```python
def predict_proba(self, d):
    e = np.array([expected(x) for x in d])
    return np.column_stack([e * (1 - self.draw), np.full(len(e), self.draw), (1 - e) * (1 - self.draw)])
```

</details>

## 4.3 `log_loss` in `ml/evaluator.py`

The mean of -ln p[row, true class] (+1e-12).

<details><summary>Solution</summary>

```python
def log_loss(p, y):
    return float(-np.mean(np.log(p[np.arange(len(y)), y] + 1e-12)))
```

</details>

## 4.4 `brier` in `ml/evaluator.py`

The mean over rows of the sum of (p - onehot) squared.

<details><summary>Solution</summary>

```python
def brier(p, y):
    onehot = np.eye(3)[y]
    return float(np.mean(((p - onehot) ** 2).sum(axis=1)))
```

</details>

## 4.5 `calibration` in `ml/evaluator.py`

Cut p(home) into `bins` equal bins (the last one includes 1.0). For every bin that has matches: its name, how many, the mean predicted and the real share of home wins.

<details><summary>Solution</summary>

```python
def calibration(p_home, home_won, bins=10):
    """Cut the predictions into bins by p(home). In a calibrated model, predicted = actual."""
    p_home, home_won = np.asarray(p_home), np.asarray(home_won, dtype=float)
    rows = []
    for i in range(bins):
        low, high = i / bins, (i + 1) / bins
        inside = (p_home >= low) & ((p_home < high) | (i == bins - 1))
        if inside.any():
            rows.append({"bin": f"{low:.1f}-{high:.1f}", "n": int(inside.sum()),
                         "predicted": float(p_home[inside].mean()), "actual": float(home_won[inside].mean())})
    return rows
```

</details>

## 4.6 `by_group` in `ml/evaluator.py`

For every group name: report() on only its rows.

<details><summary>Solution</summary>

```python
def by_group(p, y, groups):
    """The same scores for every group (a continent, friendly / tournament ...)."""
    groups = np.asarray(groups)
    return {g: report(p[groups == g], y[groups == g]) for g in sorted(set(groups))}
```

</details>

## 4.7 `grid_elo` in `ml/tuning.py`

For "same K" (no table) and "K by importance" (cfg.IMPORTANCE), every K and every H: the gaps, then the validation log loss of a softmax trained on them. Return (the best row, all rows).

<details><summary>Solution</summary>

```python
def grid_elo(matches, y, train, val, cfg, lr=1.0):
    table = []
    for imp_name, imp in [("same K", None), ("K by importance", cfg.IMPORTANCE)]:
        for k in cfg.KS:
            for h in cfg.HS:
                d = gaps(matches, k, h, cfg.START_RATING, imp)
                table.append({"k": k, "h": h, "importance": imp_name,
                              "val_loss": val_loss(d, y, train, val, lr, cfg)})
    return min(table, key=lambda r: r["val_loss"]), table
```

</details>

[<- stage 3](stage_3.md) · [all stages](README.md) · [stage 5 ->](stage_5.md)
