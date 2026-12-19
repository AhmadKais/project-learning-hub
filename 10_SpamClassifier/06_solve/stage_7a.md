# Stage 7a - The database and the app logic

Build guide for this stage: [`04_build/stage_7a.md`](../04_build/stage_7a.md)

Run the tests of this stage from your project folder:

```bash
python -m pytest -v tests/test_repositories.py tests/test_presenter.py
```

Try every function yourself first. Open the solution only after you tried and ran the test.

## 7a.1 `ScanRepository.add` in `data_access/scan_repo.py`

Insert one scan with ? placeholders (never put text into the SQL string). Keep only the first 500 characters of the message, the reasons as JSON. Return the new id.

<details><summary>Solution</summary>

```python
def add(self, subject, text, v):
    """v is a Verdict. Only the first 500 characters of the message are kept."""
    with LOCK, self.con:
        cur = self.con.execute(
            "INSERT INTO scans (subject, body_excerpt, scanned_at, probability, threshold,"
            " verdict, model_name, model_version, top_reasons, elapsed_ms)"
            " VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (subject, text[:500], datetime.now().isoformat(timespec="seconds"), v.probability,
             v.threshold, v.verdict, v.model, v.model_version, json.dumps(v.top_reasons),
             v.elapsed_ms))
    return cur.lastrowid
```

</details>

## 7a.2 `ScanRepository.history` in `data_access/scan_repo.py`

The last scans, newest first, at most limit rows, only spam or only ham when verdict is given.

<details><summary>Solution</summary>

```python
def history(self, limit=100, verdict=None):
    sql = "SELECT id, subject, body_excerpt, verdict, probability, threshold, scanned_at FROM scans"
    args = []
    if verdict in ("ham", "spam"):
        sql += " WHERE verdict = ?"
        args.append(verdict)
    sql += " ORDER BY scanned_at DESC, id DESC LIMIT ?"
    args.append(int(limit))
    return [dict(r) for r in self.con.execute(sql, args)]
```

</details>

## 7a.3 `FeedbackRepository.pending` in `data_access/feedback_repo.py`

The feedback not used for training yet, joined with its scan: id, text (the excerpt) and label.

<details><summary>Solution</summary>

```python
def pending(self):
    """Feedback not used for training yet, with the message excerpt."""
    rows = self.con.execute(
        "SELECT f.id, s.body_excerpt AS text, f.correct_label AS label FROM feedback f"
        " JOIN scans s ON s.id = f.scan_id WHERE f.used_in_training = 0"
        " ORDER BY f.submitted_at")
    return [dict(r) for r in rows]
```

</details>

## 7a.4 `FeedbackRepository.error_rate_last_week` in `data_access/feedback_repo.py`

Feedback rows of the last 7 days / scans of the last 7 days (0 when there were no scans).

<details><summary>Solution</summary>

```python
def error_rate_last_week(self, scans):
    """Share of last week's scans that users marked as wrong."""
    since = (datetime.now() - timedelta(days=7)).isoformat(timespec="seconds")
    wrong = self.con.execute("SELECT COUNT(*) FROM feedback WHERE submitted_at >= ?",
                             (since,)).fetchone()[0]
    total = scans.count_since(since)
    return wrong / total if total else 0.0
```

</details>

## 7a.5 `Presenter.on_check` in `presenter/presenter.py`

An empty message is an error. Otherwise classify through the client, remember the reply, show the verdict, show the alert message if reply["alert"], and refresh the history. A ServerError is shown, never raised.

<details><summary>Solution</summary>

```python
def on_check(self, text):
    if not text.strip():
        self.view.show_error("write or load a message first")
        return
    reply = self.call(self.client.classify, text)
    if reply:
        self.last = reply
        self.view.show_verdict(reply)
        if reply["alert"]:
            self.view.show_message("Many verdicts were marked wrong this week - time to retrain.")
        self.on_history()
```

</details>

## 7a.6 `Presenter.on_feedback` in `presenter/presenter.py`

The user says the last verdict is wrong: send the OTHER label for its scan_id and thank the user.

<details><summary>Solution</summary>

```python
def on_feedback(self):
    if self.last is None:
        self.view.show_error("check a message first - each verdict can be marked once")
        return
    label = "ham" if self.last["verdict"] == "spam" else "spam"
    if self.call(self.client.feedback, self.last["scan_id"], label):
        self.last = None
        self.view.show_message(f"Thank you - saved as {label}. It will be used next training.")
```

</details>

[<- stage 6](stage_6.md) · [all stages](README.md) · [stage 7b ->](stage_7b.md)
