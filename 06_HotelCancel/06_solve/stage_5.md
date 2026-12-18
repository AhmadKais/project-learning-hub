# Stage 5 - Threshold by cost, the reasons and the whole run

Build guide for this stage: [`04_build/stage_5.md`](../04_build/stage_5.md)

Run the tests of this stage from your project folder:

```bash
python -m pytest -v tests/test_cost.py tests/test_explainer.py tests/test_pipeline.py
```

Try every function yourself first. Open the solution only after you tried and ran the test.

## 5.1 `cost` in `ml/evaluator.py`

Money lost with threshold t: every missed cancellation (FN) is an empty room (room_price), every false alarm (FP) is a guest without a room (compensation).

<details><summary>Solution</summary>

```python
def cost(y, p, t, room_price=100, compensation=300):
    # missed cancellation = empty room, false alarm = guest without a room
    tp, fp, fn, tn = confusion(y, p, t)
    return fn * room_price + fp * compensation
```

</details>

## 5.2 `best_threshold` in `ml/evaluator.py`

Try t = 0.01, 0.02 ... 0.99. Return the t with the smallest cost and the whole table of (t, cost).

<details><summary>Solution</summary>

```python
def best_threshold(y, p, room_price=100, compensation=300):
    table = []
    for t in np.round(np.arange(0.01, 1.0, 0.01), 2):
        table.append((float(t), cost(y, p, t, room_price, compensation)))
    best = min(table, key=lambda r: r[1])
    return best[0], table
```

</details>

## 5.3 `describe` in `ml/explainer.py`

Turn a feature name into hotel words with NUMBER_WORDS and CATEGORY_WORDS: "lead_time" -> "booked 210 days ahead", a 0 uses the first text ("no special requests"), "deposit_type=Non Refund" -> "deposit: Non Refund", agent "0" -> "no travel agent", country "other" -> "guest from a less common country".

<details><summary>Solution</summary>

```python
def describe(feature, booking):
    if "=" in feature:
        col, value = feature.split("=", 1)
        if col == "country" and value == "other":
            return "guest from a less common country"
        if col == "agent" and value in ("0", "other"):
            return "no travel agent" if value == "0" else "a small travel agent"
        return CATEGORY_WORDS[col].format(value)
    value = booking.get(feature)
    zero, many = NUMBER_WORDS[feature]
    return many.format(value) if value else zero
```

</details>

## 5.4 `Explainer.contributions` in `ml/explainer.py`

For every feature that is not 0: set it to 0 (the average booking) and see how much the risk changes. The change is that feature's contribution.

<details><summary>Solution</summary>

```python
def contributions(self, x):
    # how much the risk falls if one feature is set to the average (0)
    p = self.model.predict_proba(x[None, :])[0]
    out = np.zeros(len(x))
    for j in np.nonzero(x)[0]:
        x0 = x.copy()
        x0[j] = 0.0
        out[j] = p - self.model.predict_proba(x0[None, :])[0]
    return out
```

</details>

## 5.5 `Explainer.reasons` in `ml/explainer.py`

The k features with the biggest contribution (up or down), written with describe() and a "+ " (raises the risk) or "- " (lowers it) in front. Skip one-hot columns that are 0: "not from Spain" is not a reason.

<details><summary>Solution</summary>

```python
def reasons(self, booking, k=3):
    """The k features that move the risk the most, with + (up) or - (down)."""
    x = self.encoder.transform(booking)[0]
    c = self.contributions(x)
    # a booking that is NOT from country X is not a reason, so skip "no" one-hot values
    keep = [j for j in np.argsort(-np.abs(c)) if c[j] != 0
            and ("=" not in self.names[j] or x[j] > 0)]
    return [("+ " if c[j] > 0 else "- ") + describe(self.names[j], booking)
            for j in keep[:k]]
```

</details>

## 5.6 `simple_rule` in `ml/pipeline.py`

The baseline to beat: 1 when the deposit is "Non Refund" or the booking was made more than 100 days ahead, else 0.

<details><summary>Solution</summary>

```python
def simple_rule(df):
    """Baseline: non-refundable deposit or booked more than 100 days ahead."""
    return ((df["deposit_type"] == "Non Refund") | (df["lead_time"] > 100)).values * 1.0
```

</details>

## 5.7 `prepare` in `ml/pipeline.py`

Load the file, drop the leaks, split by time and fit an Encoder on the train part only. Return the encoder and the three (table, y) parts.

<details><summary>Solution</summary>

```python
def prepare(csv_path, min_count=500):
    df, y = load_bookings(csv_path)
    df = drop_leaks(df)
    (tr, ytr), (va, yva), (te, yte) = TimeSplit().split(df, y)
    enc = Encoder(min_count).fit(tr)
    return enc, (tr, ytr), (va, yva), (te, yte)
```

</details>

## 5.8 `train_run` in `ml/pipeline.py`

The whole run: prepare, transform the three parts, make the model, train it with EarlyStopping and HistoryLogger (plus the callbacks you got), choose the threshold by cost on validation, measure on test. Return a Bundle and a dict of results.

<details><summary>Solution</summary>

```python
def train_run(csv_path, kind="logistic", hidden=32, lr=0.05, lam=1e-4, epochs=40,
              batch=128, patience=8, room_price=100, compensation=300, callbacks=None):
    enc, (tr, ytr), (va, yva), (te, yte) = prepare(csv_path)
    X, Xv, Xt = enc.transform(tr), enc.transform(va), enc.transform(te)
    model = make_model(kind, X.shape[1], hidden, lam)
    stopper = EarlyStopping(patience)
    history = HistoryLogger()
    Trainer(model, lr, epochs, batch, [stopper, history] + (callbacks or [])).fit(X, ytr, Xv, yva)
    t, costs = best_threshold(yva, model.predict_proba(Xv), room_price, compensation)
    pt = model.predict_proba(Xt)
    result = {"kind": kind, "hidden": hidden, "lr": lr, "lam": lam,
              "best_epoch": stopper.best_epoch, "threshold": t, "costs": costs,
              "test": metrics(yte, pt), "test_at_t": metrics(yte, pt, t),
              "rule": metrics(yte, simple_rule(te)), "nobody": float((yte == 0).mean()),
              "history": history.history, "sizes": [len(ytr), len(yva), len(yte)],
              "by_hotel": by_hotel(te, yte, pt)}
    info = {"kind": kind, "test_auc": result["test"]["auc"], "features": X.shape[1]}
    return Bundle(model, enc, t, info), result
```

</details>

[<- stage 4](stage_4.md) · [all stages](README.md) · [stage 6a ->](stage_6a.md)
