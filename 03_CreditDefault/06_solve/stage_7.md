# Stage 7 - The two windows and their controllers

Build guide for this stage: [`04_build/stage_7.md`](../04_build/stage_7.md)

Run the tests of this stage from your project folder:

```bash
python -m pytest -v tests/test_controllers_layers.py
```

Try every function yourself first. Open the solution only after you tried and ran the test.

## 7.1 `DeskController.to_customer` in `controllers/desk_controller.py`

For every field: the text without commas and spaces as an int. A bad one -> ServerError("invalid_field", ..., field) so the window can paint it red.

<details><summary>Solution</summary>

```python
def to_customer(self, texts):
    """The form's texts -> whole numbers. A bad box is named, so the window can paint it red."""
    customer = {}
    for field in self.cfg.FIELDS:
        text = texts.get(field, "").replace(",", "").strip()
        try:
            customer[field] = int(text)
        except ValueError:
            raise ServerError("invalid_field", f"{field} must be a whole number", field)
    return customer
```

</details>

## 7.2 `DeskController.export` in `controllers/desk_controller.py`

Get the risk list from the server (it logs the export) and write it to a CSV: customer_ref, risk, 3 reasons, contacted_by. Return how many rows.

<details><summary>Solution</summary>

```python
def export(self, path):
    """Write the risk list to a CSV file on this computer. The server writes the export in its log."""
    rows = self.client.export()
    with open(path, "w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["customer_ref", "risk", "reason 1", "reason 2", "reason 3", "contacted_by"])
        for r in rows:
            writer.writerow([r["customer_ref"], r["risk"], *(r["reasons"] + ["", "", ""])[:3],
                             r["contacted_by"] or ""])
    return len(rows)
```

</details>

## 7.3 `TrainController.train` in `controllers/train_controller.py`

Load the data once; a run row for each model; HistoryLogger (saves epochs) and LiveChart for each; train_both; finish both runs; the validation report; save the bundle; ("done", val, main, threshold, report) on the queue. Any error -> ("error", text).

<details><summary>Solution</summary>

```python
def train(self, settings):
    try:
        if self.data is None:
            self.data = Data(self.cfg)
        ids = {m: self.runs.start(m, settings) for m in ("logistic", "network")}
        logs = {m: HistoryLogger(lambda row, m=m: self.runs.add_epoch(ids[m], row)) for m in ids}
        run = train_both(self.data, self.cfg, settings, [logs["logistic"], LiveChart(self.q, "logistic")],
                         [logs["network"], LiveChart(self.q, "network")])
        for m in ids:
            self.runs.finish(ids[m], run["val"][m], run["threshold"])
        Z, va = run["Z"], self.data.val
        result = report(self.data.y[va], run[run["main"]].predict_proba(Z[va]), run["threshold"])
        save_bundle(self.cfg.BUNDLE_DIR, run["pre"], run["logistic"], run["network"], run["main"],
                    run["threshold"], self.cfg, {"val_auc": round(result["auc"], 4)})
        self.last = run
        self.q.put(("done", run["val"], run["main"], run["threshold"], result))
    except Exception as e:          # the window must hear about any failure
        self.q.put(("error", str(e)))
```

</details>

[<- stage 6b](stage_6b.md) · [all stages](README.md)
