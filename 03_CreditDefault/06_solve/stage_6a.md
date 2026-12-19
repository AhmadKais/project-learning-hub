# Stage 6a - The bundle, the scoring service, the database and the login

Build guide for this stage: [`04_build/stage_6a.md`](../04_build/stage_6a.md)

Run the tests of this stage from your project folder:

```bash
python -m pytest -v tests/test_bundle_scorer.py tests/test_repositories_auth.py
```

Try every function yourself first. Open the solution only after you tried and ran the test.

## 6a.1 `save_bundle` in `ml/bundle.py`

version = cfg.MODEL_VERSION + the time ("-%Y%m%d-%H%M%S"), new for every training. model.json = version, main, threshold, the preprocessor's dict and both models' parameters as lists. meta.json = version, time, results and the sha256 of model.json.

<details><summary>Solution</summary>

```python
def save_bundle(folder, pre, logistic, network, main, threshold, cfg, results=None):
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    version = cfg.MODEL_VERSION + time.strftime("-%Y%m%d-%H%M%S")   # new for every training
    model = {"model_version": version, "main": main, "threshold": threshold,
             "preprocessor": pre.to_dict(),
             "logistic": {k: v.tolist() for k, v in logistic.get_params().items()},
             "network": {k: v.tolist() for k, v in network.get_params().items()}}
    (folder / "model.json").write_text(json.dumps(model), encoding="utf-8")
    meta = {"model_version": version, "created": time.strftime("%Y-%m-%d %H:%M"),
            "results": results or {}, "sha256": sha(folder / "model.json")}
    (folder / "meta.json").write_text(json.dumps(meta, indent=1), encoding="utf-8")
    return folder
```

</details>

## 6a.2 `load_bundle` in `ml/bundle.py`

Both files exist; the sha256 matches; every NEEDED key is there; the logistic w and the network W1 fit the number of features; main is logistic or network; 0 < threshold < 1. Otherwise BundleError.

<details><summary>Solution</summary>

```python
def load_bundle(folder):
    folder = Path(folder)
    if not (folder / "model.json").is_file() or not (folder / "meta.json").is_file():
        raise BundleError("model.json or meta.json is missing")
    meta = json.loads((folder / "meta.json").read_text(encoding="utf-8"))
    if sha(folder / "model.json") != meta.get("sha256"):
        raise BundleError("model.json was changed after training - refusing to load")
    model = json.loads((folder / "model.json").read_text(encoding="utf-8"))
    missing = NEEDED - set(model)
    if missing:
        raise BundleError(f"missing in model.json: {', '.join(sorted(missing))}")
    n = len(model["preprocessor"]["names"])
    if len(model["logistic"]["w"]) != n or len(model["network"]["W1"]) != n:
        raise BundleError("the weights do not fit the features")
    if model["main"] not in ("logistic", "network") or not 0 < model["threshold"] < 1:
        raise BundleError("main must be logistic or network, and the threshold between 0 and 1")
    return model, meta
```

</details>

## 6a.3 `ScoringService.check` in `ml/scorer.py`

A dict with all 23 fields (else BadCustomer naming the first missing); check_customer (else BadCustomer with the field name); return clean_codes of the values.

<details><summary>Solution</summary>

```python
def check(self, customer):
    """Every field must be there, a whole number, and in its range. Returns the row."""
    if not isinstance(customer, dict):
        raise BadCustomer("customer must be an object with the 23 fields")
    missing = [f for f in self.cfg.FIELDS if f not in customer]
    if missing:
        raise BadCustomer(f"missing: {', '.join(missing[:5])}", missing[0])
    values = [customer[f] for f in self.cfg.FIELDS]
    problem = check_customer(values, self.cfg.FIELDS)
    if problem:
        raise BadCustomer(problem, problem.split(" ")[0])
    return clean_codes(values, self.cfg.FIELDS)
```

</details>

## 6a.4 `ScoringService.score` in `ml/scorer.py`

check; the main model's risk; call = risk >= threshold; three reasons. Return risk (3 decimals), call, reasons, model_version.

<details><summary>Solution</summary>

```python
def score(self, customer):
    row = self.check(customer)
    risk = float(self.risks([row])[0])
    clean = dict(zip(self.cfg.FIELDS, row))
    return {"risk": round(risk, 3), "call": risk >= self.threshold,
            "reasons": self.explainer.reasons(clean), "model_version": self.version}
```

</details>

## 6a.5 `ScoreRepository.risk_list` in `data_access/repositories.py`

One query: the top part of the customers by risk (LIMIT = count * part, at least 1). reasons come back from JSON.

<details><summary>Solution</summary>

```python
def risk_list(self, part=0.10):
    """The top part of the customers by risk, the riskiest first."""
    rows = self.db.read("SELECT customer_ref, risk, reasons, contacted_by, contacted_at FROM scores "
                        "ORDER BY risk DESC LIMIT MAX(1, (SELECT CAST(COUNT(*) * ? AS INTEGER) FROM scores))",
                        (part,))
    for r in rows:
        r["reasons"] = json.loads(r["reasons"])
    return rows
```

</details>

## 6a.6 `ScoreRepository.mark_contacted` in `data_access/repositories.py`

UPDATE only if nobody marked it yet (contacted_by IS NULL). Return True if this agent marked it.

<details><summary>Solution</summary>

```python
def mark_contacted(self, customer_ref, username):
    """Only the first agent marks it - so two agents do not call the same customer."""
    with self.db.lock, self.db.conn:
        cur = self.db.conn.execute("UPDATE scores SET contacted_by = ?, contacted_at = datetime('now', "
                                   "'localtime') WHERE customer_ref = ? AND contacted_by IS NULL",
                                   (username, customer_ref))
    return cur.rowcount == 1
```

</details>

## 6a.7 `Auth.login` in `server/auth.py`

Locked -> (None, "locked"). bcrypt.checkpw against the stored hash (an unknown name checks against DUMMY, so the time is the same); log the try. Wrong -> (None, "wrong"). Right -> a token for TOKEN_MINUTES -> (token, role).

<details><summary>Solution</summary>

```python
def login(self, username, password):
    """Return (token, role), or (None, "locked") / (None, "wrong")."""
    if self.locked(username):
        return None, "locked"
    user = self.users.find(username)
    stored = user["pw_hash"] if user else DUMMY          # the same work for an unknown name
    ok = bcrypt.checkpw(password.encode("utf-8"), stored.encode()) and user is not None
    self.users.log_attempt(username, ok, self.clock())   # every try is written down
    if not ok:
        return None, "wrong"
    token = secrets.token_urlsafe(24)
    with self.lock:
        self.tokens[token] = (username, user["role"], self.clock() + self.cfg.TOKEN_MINUTES * 60)
    return token, user["role"]
```

</details>

## 6a.8 `Auth.who` in `server/auth.py`

(name, role) of a token that has not expired; an old one is deleted. Anything else -> None.

<details><summary>Solution</summary>

```python
def who(self, token):
    """(username, role) for a valid token, else None. An old token is removed."""
    with self.lock:
        entry = self.tokens.get(token) if isinstance(token, str) else None
        if entry and entry[2] < self.clock():
            del self.tokens[token]
            entry = None
    return entry[:2] if entry else None
```

</details>

[<- stage 5](stage_5.md) · [all stages](README.md) · [stage 6b ->](stage_6b.md)
