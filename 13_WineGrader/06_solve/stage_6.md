# Stage 6 - Tuning, callbacks and learned weights

Build guide for this stage: [`04_build/stage_6.md`](../04_build/stage_6.md)

Run the tests of this stage from your project folder:

```bash
python -m pytest -v tests/test_folds_distances.py tests/test_callbacks_weights.py
```

Try every function yourself first. Open the solution only after you tried and ran the test.

## 6.1 `FoldDistances.changed` in `ml/fold_distances.py`

A new matrix where feature i has weight new_w: D + (new_w - w[i]) * column(i). Do not change self.

<details><summary>Solution</summary>

```python
def changed(self, i, new_w):
    return self.D + (new_w - self.w[i]) * self.column(i)
```

</details>

## 6.2 `FoldDistances.nearest` in `ml/fold_distances.py`

argpartition for the kmax smallest of every row, then order them by (distance, row) with np.lexsort. Return (rows, distances), both n x kmax.

<details><summary>Solution</summary>

```python
def nearest(self, D=None):
    """The kmax nearest training wines of every validation wine, nearest first."""
    D = self.D if D is None else D
    part = np.argpartition(D, self.kmax - 1, axis=1)[:, :self.kmax]
    d = np.take_along_axis(D, part, axis=1)
    order = np.lexsort((part, d), axis=1)
    return np.take_along_axis(part, order, axis=1), np.take_along_axis(d, order, axis=1)
```

</details>

## 6.3 `FoldDistances.predict` in `ml/fold_distances.py`

The same vote as k-NN, for all the validation wines at once: the first k neighbours, root the distances, votes, a score per grade, the tie rule (the nearest wins a tie).

<details><summary>Solution</summary>

```python
def predict(self, k, alpha, near=None):
    rows, d = self.nearest() if near is None else near
    rows, d = rows[:, :k], d[:, :k] ** (1 / self.p)
    labels = self.ytr[rows]
    votes = 1.0 / (d + 1e-9) / self.prior[labels] ** alpha
    score = np.zeros((len(rows), 3))
    for c in range(3):
        score[:, c] = (votes * (labels == c)).sum(axis=1)
    nearest = labels[:, 0]
    tied = score == score.max(axis=1, keepdims=True)
    return np.where(tied[np.arange(len(rows)), nearest], nearest, score.argmax(axis=1))
```

</details>

## 6.4 `Checkpoint.on_end` in `ml/callbacks.py`

A better value of `watch` (bigger for max, smaller for min) -> keep it, a deep copy of logs["state"] and the step.

<details><summary>Solution</summary>

```python
def on_end(self, step, logs):
    if self.better(logs[self.watch]):
        self.best = logs[self.watch]
        self.state = copy.deepcopy(logs.get("state"))
        self.best_step = step
```

</details>

## 6.5 `EarlyStopping.on_end` in `ml/callbacks.py`

Better by more than min_delta -> remember it, wait = 0. Otherwise wait + 1; stop = True when wait reaches patience.

<details><summary>Solution</summary>

```python
def on_end(self, step, logs):
    value = logs[self.watch]
    gain = 0 if self.best is None else (value - self.best if self.mode == "max" else self.best - value)
    if self.best is None or gain > self.min_delta:
        self.best = value
        self.wait = 0
    else:
        self.wait += 1
        self.stop = self.wait >= self.patience
```

</details>

## 6.6 `sweep_k` in `ml/tuning.py`

For every k in cfg.KS: the mean (macro-F1, recall of high) over the folds; a row per k; stop when EarlyStopping (patience cfg.K_PATIENCE) says so.

<details><summary>Solution</summary>

```python
def sweep_k(fds, alpha, cfg, nears):
    rows = []
    stopper = EarlyStopping("macro_f1", "max", patience=cfg.K_PATIENCE)
    for k in cfg.KS:
        f1, recall_high = mean_score(fds, k, alpha, nears)
        rows.append({"k": k, "macro_f1": f1, "recall_high": recall_high})
        stopper.on_end(k, rows[-1])
        if stopper.stop:
            break
    return rows
```

</details>

## 6.7 `choose` in `ml/tuning.py`

Find the best macro-F1. Among the rows within near_best of it, return the one with the best recall of high wines (then the best F1).

<details><summary>Solution</summary>

```python
def choose(table, near_best):
    """Among the settings within near_best of the best F1, take the best recall of high wines."""
    top = max(r["macro_f1"] for r in table)
    close = [r for r in table if r["macro_f1"] >= top - near_best]
    return max(close, key=lambda r: (r["recall_high"], r["macro_f1"]))
```

</details>

## 6.8 `learn_weights` in `ml/weights.py`

Start with all weights 1 and the score of the inner folds. In every round, for every feature and every factor: try w[i] * factor on all the folds (changed + nearest); better by more than MIN_GAIN -> commit it. Call the callbacks at the end of every round (round 0 too); stop when one says stop. Return (w, best score).

<details><summary>Solution</summary>

```python
def learn_weights(X, y, k, p, alpha, cfg, callbacks=(), seed=0):
    w = np.ones(X.shape[1])
    fds = inner_folds(X, y, w, p, cfg, seed)
    best = mean_score(fds, k, alpha)[0]
    stopper = EarlyStopping("score", "max", patience=1, min_delta=cfg.MIN_GAIN)
    callbacks = [stopper, *callbacks]
    for cb in callbacks:
        cb.on_end(0, {"score": best, "weights": w.tolist(), "state": w.copy()})
    for rnd in range(1, cfg.MAX_ROUNDS + 1):
        for i in range(len(w)):
            for factor in cfg.FACTORS:
                new = w[i] * factor
                if new == w[i]:
                    continue
                Ds = [f.changed(i, new) for f in fds]
                score = mean_score(fds, k, alpha, [f.nearest(D) for f, D in zip(fds, Ds)])[0]
                if score > best + cfg.MIN_GAIN:
                    best = score
                    for f, D in zip(fds, Ds):
                        f.commit(i, new, D)
                    w[i] = new
        for cb in callbacks:
            cb.on_end(rnd, {"score": best, "weights": w.tolist(), "state": w.copy()})
        if any(cb.stop for cb in callbacks):
            break
    return w, best
```

</details>

[<- stage 5](stage_5.md) · [all stages](README.md) · [stage 6b ->](stage_6b.md)
