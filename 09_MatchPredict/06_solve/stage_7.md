# Stage 7 - The two windows and their controllers

Build guide for this stage: [`04_build/stage_7.md`](../04_build/stage_7.md)

Run the tests of this stage from your project folder:

```bash
python -m pytest -v tests/test_controllers_layers.py
```

Try every function yourself first. Open the solution only after you tried and ran the test.

## 7.1 `ClientController.login` in `controllers/client_controller.py`

Both name and password typed (else bad_field). Make the client, log in, remember it and the sorted team names from ratings(). Return the role.

<details><summary>Solution</summary>

```python
def login(self, host, username, password):
    if not username or not password:
        raise ServerError("bad_field", "type your name and password")
    client = self.make_client(host or self.cfg.HOST, self.cfg.PORT, self.cfg.CERT)
    role = client.login(username, password)
    self.client = client
    self.teams = sorted(t for t, _ in client.ratings())
    return role
```

</details>

## 7.2 `ClientController.parse_groups` in `controllers/client_controller.py`

One group per non-empty line, names split by commas and stripped. Any name not in teams -> ServerError("bad_field", the first 5 unknown).

<details><summary>Solution</summary>

```python
def parse_groups(self, text):
    """One group per line, 4 teams split by commas."""
    groups = [[t.strip() for t in line.split(",")] for line in text.strip().splitlines() if line.strip()]
    unknown = [t for g in groups for t in g if t not in self.teams]
    if unknown:
        raise ServerError("bad_field", f"unknown teams: {', '.join(unknown[:5])}")
    return groups
```

</details>

## 7.3 `TrainController.train` in `controllers/train_controller.py`

Load the data once. Start a run in the database; a HistoryLogger that saves every epoch and a LiveChart. train_model with a history list; finish the run with the validation log loss; store the ratings from 1990; save the bundle; put ("done", ...) on the queue. Any error -> ("error", text) on the queue.

<details><summary>Solution</summary>

```python
def train(self, k, h, importance, lr):
    try:
        if self.data is None:
            self.data = Data(self.cfg)
        run_id = self.runs.start(k, h, importance, lr)
        log = HistoryLogger(lambda row: self.runs.add_epoch(run_id, row))
        history = []
        rater, model, d = train_model(self.data, k, h, importance_of(importance, self.cfg), lr, self.cfg,
                                      [log, LiveChart(self.q)], history)
        va = self.data.val
        val = log_loss(model.predict_proba(d[va]), self.data.y[va])
        self.runs.finish(run_id, val)
        self.ratings.replace_all([r for r in history if r[1] >= "1990"])
        save_bundle(self.cfg.BUNDLE_DIR, rater, model.net, self.cfg, self.data.continents, {"val_logloss": val})
        self.q.put(("done", val, model.stopper.best_epoch, rater.top(10)))
    except Exception as e:          # the window must hear about any failure
        self.q.put(("error", str(e)))
```

</details>

[<- stage 6b](stage_6b.md) · [all stages](README.md)
