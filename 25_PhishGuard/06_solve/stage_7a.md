# Stage 7a - The database

Build guide for this stage: [`04_build/stage_7a.md`](../04_build/stage_7a.md)

Run the tests of this stage from your project folder:

```bash
python -m pytest -v tests/test_repositories.py
```

Try every function yourself first. Open the solution only after you tried and ran the test.

## 7a.1 `ScanRepository.add` in `phishguard/data/repositories.py`

Insert the scan (? parameters only - the URL is attacker input), then its 18 rows in features_log. Return the scan id.

<details><summary>Solution</summary>

```python
def add(self, r):
    """r is a ScanResult. Saves the scan and its 18 feature rows."""
    cur = self.db.write(
        "INSERT INTO scans (url, host, scanned_at, probability, threshold, verdict,"
        " model_version, top_reasons, elapsed_ms) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
        (r.url, r.host, now(), r.probability, r.threshold, r.verdict, r.model_version,
         json.dumps(r.reasons), r.elapsed_ms))
    rows = [(cur.lastrowid, n, v, r.contributions[n]) for n, v in r.raw_values.items()]
    self.db.write_many("INSERT INTO features_log VALUES (?, ?, ?, ?)", rows)
    return cur.lastrowid
```

</details>

## 7a.2 `ScanRepository.history` in `phishguard/data/repositories.py`

The last scans, newest first, at most limit rows.

<details><summary>Solution</summary>

```python
def history(self, limit=200):
    return self.db.read("SELECT id, url, scanned_at, verdict, probability, threshold,"
                        " user_feedback FROM scans ORDER BY id DESC LIMIT ?", (int(limit),))
```

</details>

## 7a.3 `ScanRepository.set_feedback` in `phishguard/data/repositories.py`

Set user_feedback of one scan. Return True when a row was changed.

<details><summary>Solution</summary>

```python
def set_feedback(self, scan_id, feedback):
    return self.db.write("UPDATE scans SET user_feedback = ? WHERE id = ?",
                         (feedback, scan_id)).rowcount == 1
```

</details>

## 7a.4 `ScanRepository.wrong_features` in `phishguard/data/repositories.py`

The proposal's query: for the scans marked "wrong", the 5 features with the biggest average |contribution|.

<details><summary>Solution</summary>

```python
def wrong_features(self):
    """Which features pushed the scans the users marked as wrong."""
    return self.db.read(
        "SELECT f.feature_name, COUNT(*) AS times, ROUND(AVG(f.contribution), 3) AS avg_contribution"
        " FROM features_log f JOIN scans s ON s.id = f.scan_id WHERE s.user_feedback = 'wrong'"
        " GROUP BY f.feature_name ORDER BY ABS(AVG(f.contribution)) DESC LIMIT 5")
```

</details>

## 7a.5 `DatasetRepository.leaking_domains` in `phishguard/data/repositories.py`

The proposal's sanity query: domains that are in train AND test. Must return no rows.

<details><summary>Solution</summary>

```python
def leaking_domains(self):
    """The sanity query of the proposal: must return zero rows."""
    return self.db.read(
        "SELECT registrable_domain, COUNT(DISTINCT split) AS splits FROM dataset_urls"
        " WHERE split IN ('train', 'test') GROUP BY registrable_domain HAVING splits > 1")
```

</details>

[<- stage 6](stage_6.md) · [all stages](README.md) · [stage 7b ->](stage_7b.md)
