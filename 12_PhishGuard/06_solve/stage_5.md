# Stage 5 - Callbacks, monitoring and tuning

Build guide for this stage: [`04_build/stage_5.md`](../04_build/stage_5.md)

Run the tests of this stage from your project folder:

```bash
python -m pytest -v tests/test_callbacks.py tests/test_evaluator.py tests/test_tuning.py
```

Try every function yourself first. Open the solution only after you tried and ran the test.

## 5.1 `confusion` in `phishguard/ml/evaluator.py`

Count tp, fp, fn, tn when p >= t means "phishing".

<details><summary>Solution</summary>

```python
def confusion(y, p, t):
    pred = p >= t
    return {"tp": int((pred & (y == 1)).sum()), "fp": int((pred & (y == 0)).sum()),
            "fn": int((~pred & (y == 1)).sum()), "tn": int((~pred & (y == 0)).sum())}
```

</details>

## 5.2 `metrics` in `phishguard/ml/evaluator.py`

precision (1.0 when nothing is flagged), recall, f1 and accuracy, together with the four counts in one dict.

<details><summary>Solution</summary>

```python
def metrics(y, p, t=0.5):
    c = confusion(y, p, t)
    precision = c["tp"] / (c["tp"] + c["fp"]) if c["tp"] + c["fp"] else 1.0
    recall = c["tp"] / (c["tp"] + c["fn"]) if c["tp"] + c["fn"] else 0.0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    return dict(c, precision=precision, recall=recall, f1=f1, accuracy=(c["tp"] + c["tn"]) / len(y))
```

</details>

## 5.3 `auc` in `phishguard/ml/evaluator.py`

The chance that a random phishing URL gets a higher p than a random legitimate one: rank all p (pandas rank), then (sum of the phishing ranks - n1(n1+1)/2) / (n1 * n0).

<details><summary>Solution</summary>

```python
def auc(y, p):
    ranks = pd.Series(p).rank().values
    n1, n0 = int((y == 1).sum()), int((y == 0).sum())
    if n1 == 0 or n0 == 0:
        return 0.5
    return float((ranks[y == 1].sum() - n1 * (n1 + 1) / 2) / (n1 * n0))
```

</details>

## 5.4 `Checkpoint.on_epoch_end` in `phishguard/ml/callbacks.py`

When val_f1 is the best so far: remember it, the epoch, and a COPY of w and b.

<details><summary>Solution</summary>

```python
def on_epoch_end(self, trainer, epoch, logs):
    if logs["val_f1"] > self.best_f1:
        self.best_f1 = logs["val_f1"]
        self.best_epoch = epoch
        self.saved = (trainer.model.w.copy(), trainer.model.b)
```

</details>

## 5.5 `EarlyStopping.on_epoch_end` in `phishguard/ml/callbacks.py`

A better val_f1 resets the wait; otherwise wait += 1 and after patience epochs set trainer.stop = True.

<details><summary>Solution</summary>

```python
def on_epoch_end(self, trainer, epoch, logs):
    if logs["val_f1"] > self.best:
        self.best, self.wait = logs["val_f1"], 0
    else:
        self.wait += 1
        if self.wait >= self.patience:
            trainer.stop = True
```

</details>

## 5.6 `ReduceLR.on_epoch_end` in `phishguard/ml/callbacks.py`

A better val_f1 resets the wait; after patience epochs without one, multiply the model's lr by factor and start waiting again.

<details><summary>Solution</summary>

```python
def on_epoch_end(self, trainer, epoch, logs):
    if logs["val_f1"] > self.best:
        self.best, self.wait = logs["val_f1"], 0
    else:
        self.wait += 1
        if self.wait >= self.patience:
            trainer.model.lr *= self.factor
            self.wait = 0
```

</details>

## 5.7 `Trainer.fit` in `phishguard/ml/trainer.py`

Start the model, then every epoch: train_epoch, the validation metrics at 0.5, a logs dict (epoch, train_loss, val_loss, val_precision, val_recall, val_f1, lr) added to history, every callback's on_epoch_end; stop when self.stop. At the end call on_train_end and save the duration.

<details><summary>Solution</summary>

```python
def fit(self, X, y, Xv, yv):
    start = time.time()
    self.model.start(X.shape[1])
    for epoch in range(1, self.epochs + 1):
        self.model.train_epoch(X, y, self.batch)
        m = metrics(yv, self.model.predict_proba(Xv))
        logs = {"epoch": epoch, "train_loss": self.model.loss(X, y),
                "val_loss": self.model.loss(Xv, yv), "val_precision": m["precision"],
                "val_recall": m["recall"], "val_f1": m["f1"], "lr": self.model.lr}
        self.history.append(logs)
        for cb in self.callbacks:
            cb.on_epoch_end(self, epoch, logs)
        if self.stop:
            break
    for cb in self.callbacks:
        cb.on_train_end(self)
    self.duration = time.time() - start
    return self.history
```

</details>

## 5.8 `domain_folds` in `phishguard/ml/tuning.py`

Give every DOMAIN a fold number (shuffle the sorted domains, then 0, 1, ... k-1, 0, 1 ...). Return k pairs (train rows, test rows).

<details><summary>Solution</summary>

```python
def domain_folds(domains, k=5, seed=42):
    """Every domain goes to one fold, so no site is in train and test of the same fold."""
    names = np.random.default_rng(seed).permutation(sorted(set(domains)))
    fold_of = {d: i % k for i, d in enumerate(names)}
    fold = np.array([fold_of[d] for d in domains])
    return [(np.where(fold != i)[0], np.where(fold == i)[0]) for i in range(k)]
```

</details>

## 5.9 `cross_validate` in `phishguard/ml/tuning.py`

Run run_fold on every fold and return the mean and std of precision, recall and f1, and the seconds it took.

<details><summary>Solution</summary>

```python
def cross_validate(name, params, X, y, domains, k=5):
    start = time.time()
    rows = [run_fold(name, params, X, y, tr, te) for tr, te in domain_folds(domains, k)]
    out = {m: (float(np.mean([r[m] for r in rows])), float(np.std([r[m] for r in rows])))
           for m in ("precision", "recall", "f1")}
    out["seconds"] = time.time() - start
    return out
```

</details>

[<- stage 4](stage_4.md) · [all stages](README.md) · [stage 6 ->](stage_6.md)
