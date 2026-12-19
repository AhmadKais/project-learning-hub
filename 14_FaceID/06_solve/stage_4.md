# Stage 4 - Tuning, strangers and the reject rule

Build guide for this stage: [`04_build/stage_4.md`](../04_build/stage_4.md)

Run the tests of this stage from your project folder:

```bash
python -m pytest -v tests/test_reject.py tests/test_tuning.py
```

Try every function yourself first. Open the solution only after you tried and ran the test.

## 4.1 `accuracy` in `ml/evaluator.py`

The share of equal answers.

<details><summary>Solution</summary>

```python
def accuracy(y, pred):
    return float((np.asarray(y) == np.asarray(pred)).mean())
```

</details>

## 4.2 `per_person` in `ml/evaluator.py`

{name: accuracy on that person's photos} for every person that appears in y.

<details><summary>Solution</summary>

```python
def per_person(names, y, pred):
    """{name: accuracy} for every person in y."""
    y, pred = np.asarray(y), np.asarray(pred)
    return {names[c]: accuracy(y[y == c], pred[y == c]) for c in sorted(set(y))}
```

</details>

## 4.3 `rejection_rates` in `ml/evaluator.py`

(share of known photos with p >= t, share of stranger photos with p < t).

<details><summary>Solution</summary>

```python
def rejection_rates(p_known, p_strangers, t_prob):
    """(share of known photos accepted, share of stranger photos rejected)."""
    accepted = float((np.asarray(p_known) >= t_prob).mean())
    rejected = float((np.asarray(p_strangers) < t_prob).mean())
    return accepted, rejected
```

</details>

## 4.4 `choose_t_face` in `ml/reject.py`

factor times the biggest reconstruction error of a real validation face.

<details><summary>Solution</summary>

```python
def choose_t_face(val_errors, factor=2.0):
    """The face threshold: `factor` times the largest error of a real validation face."""
    return float(np.max(val_errors) * factor)
```

</details>

## 4.5 `choose_t_prob` in `ml/reject.py`

Try every probability that appears as t. Keep only the t's that accept at least min_accepted of the known; of those, the one that rejects the most strangers (the first one on a tie).

<details><summary>Solution</summary>

```python
def choose_t_prob(p_known, p_strangers, min_accepted=0.9):
    """The threshold that rejects the most strangers while keeping min_accepted of the known."""
    p_known, p_strangers = np.asarray(p_known), np.asarray(p_strangers)
    best_t, best_rejected = 0.0, -1.0
    for t in np.unique(np.concatenate([p_known, p_strangers])):
        if (p_known >= t).mean() < min_accepted:
            continue
        rejected = (p_strangers < t).mean()
        if rejected > best_rejected:
            best_t, best_rejected = float(t), rejected
    return best_t
```

</details>

## 4.6 `RejectRule.decide` in `ml/reject.py`

Two questions in this order: error > t_face -> "not_a_face"; the biggest probability < t_prob -> "unknown"; otherwise the person's name. Return (result, the biggest probability).

<details><summary>Solution</summary>

```python
def decide(self, recon_error, p, names):
    """p = the softmax probabilities of one photo. Returns (result, confidence)."""
    best = int(np.argmax(p))
    confidence = float(p[best])
    if recon_error > self.t_face:
        return "not_a_face", confidence
    if confidence < self.t_prob:
        return "unknown", confidence
    return names[best], confidence
```

</details>

## 4.7 `train_one` in `ml/tuning.py`

PCA(k) on the train rows, coefficients for all rows, a SoftmaxClassifier, a Trainer with EarlyStopping (and the extra callbacks). Return (pca, model, history, the EarlyStopping).

<details><summary>Solution</summary>

```python
def train_one(X, y, train, val, k, lr, lam, cfg, callbacks=()):
    """PCA on train, softmax on its coefficients. Returns (pca, model, history, stopper)."""
    pca = PCA(k, cfg.POWER_TOL, cfg.POWER_MAX_ITER).fit(X[train])
    Z = pca.coefficients(X)
    model = SoftmaxClassifier(y.max() + 1, lr, lam, cfg.BATCH, cfg.SEED)
    stopper = EarlyStopping(cfg.PATIENCE)
    history = Trainer(model, [stopper, *callbacks], cfg.EPOCHS).fit(Z[train], y[train], Z[val], y[val])
    return pca, model, history, stopper
```

</details>

## 4.8 `grid_search` in `ml/tuning.py`

For every k, lr, lam of the grid: train_one, then the validation accuracy and cross-entropy. Sort: best accuracy first, a tie broken by the smaller cross-entropy.

<details><summary>Solution</summary>

```python
def grid_search(X, y, train, val, cfg):
    """One row per setting, best validation accuracy first."""
    rows = []
    for k in cfg.K_GRID:
        for lr in cfg.LR_GRID:
            for lam in cfg.LAM_GRID:
                pca, model, history, stopper = train_one(X, y, train, val, k, lr, lam, cfg)
                Z = pca.coefficients(X[val])
                acc = float((model.predict(Z) == y[val]).mean())
                ce = float(model.cross_entropy(Z, y[val]))
                rows.append({"k": k, "lr": lr, "lam": lam, "val_acc": acc, "val_ce": ce, "epochs": len(history)})
    rows.sort(key=lambda r: (-r["val_acc"], r["val_ce"]))  # a tie is broken by the cross-entropy
    return rows
```

</details>

## 4.9 `strangers` in `ml/pipeline.py`

Choose the strangers; the known people are everyone else. Split per person and keep only rows of known people. train_one. pmax = the biggest probability of every photo. Choose t_prob on known validation vs validation strangers; measure on known test vs test strangers. Return the dict (see the test and train.py).

<details><summary>Solution</summary>

```python
def strangers(X, names, cfg, k, lr, lam):
    """Train WITHOUT 10 people. Choose t_prob on 5 of them, measure on the other 5."""
    s_val, s_test = dataset.choose_strangers(names, cfg.STRANGERS_VAL, cfg.STRANGERS_TEST, cfg.SEED)
    known = sorted(set(names) - set(s_val) - set(s_test))
    y = dataset.labels(names, known)
    train, val, test = dataset.split_per_person(names, cfg.SEED, cfg.SPLIT)
    train, val, test = train[y[train] >= 0], val[y[val] >= 0], test[y[test] >= 0]
    pca, model, _, _ = train_one(X, y, train, val, k, lr, lam, cfg)
    pmax = model.predict_proba(pca.coefficients(X)).max(axis=1)
    sv, st = dataset.rows_of(names, s_val), dataset.rows_of(names, s_test)
    t_prob = choose_t_prob(pmax[val], pmax[sv], cfg.MIN_KNOWN_ACCEPTED)
    acc_val, rej_val = rejection_rates(pmax[val], pmax[sv], t_prob)
    acc_test, rej_test = rejection_rates(pmax[test], pmax[st], t_prob)
    return {"t_prob": t_prob, "known_accepted_val": acc_val, "strangers_rejected_val": rej_val,
            "known_accepted": acc_test, "strangers_rejected": rej_test,
            "strangers_val": s_val, "strangers_test": s_test, "pmax_known": pmax[test].tolist(),
            "pmax_strangers": pmax[st].tolist()}
```

</details>

[<- stage 3](stage_3.md) · [all stages](README.md) · [stage 5 ->](stage_5.md)
