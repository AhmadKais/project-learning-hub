# Stage 6a - The checked bundle, the database and the passwords

Build guide for this stage: [`04_build/stage_6a.md`](../04_build/stage_6a.md)

Run the tests of this stage from your project folder:

```bash
python -m pytest -v tests/test_bundle.py tests/test_repositories.py tests/test_auth.py
```

Try every function yourself first. Open the solution only after you tried and ran the test.

## 6a.1 `Bundle.sha256` in `ml/bundle.py`

The SHA-256 of model.npz and encoder.json together (read the bytes of both files in this order).

<details><summary>Solution</summary>

```python
@staticmethod
def sha256(folder):
    h = hashlib.sha256()
    for name in ["model.npz", "encoder.json"]:
        h.update((Path(folder) / name).read_bytes())
    return h.hexdigest()
```

</details>

## 6a.2 `Bundle.save` in `ml/bundle.py`

Write model.npz (np.savez of the weights), encoder.json (kind, hidden, threshold, info and the encoder dict) and bundle.sha256. No pickle: it can run code.

<details><summary>Solution</summary>

```python
def save(self, folder):
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    np.savez(folder / "model.npz", **self.model.get_params())
    meta = {"kind": self.model.kind, "hidden": getattr(self.model, "hidden", 0),
            "threshold": self.threshold, "info": self.info,
            "encoder": self.encoder.to_dict()}
    (folder / "encoder.json").write_text(json.dumps(meta), encoding="utf-8")
    (folder / "bundle.sha256").write_text(Bundle.sha256(folder))
```

</details>

## 6a.3 `Bundle.load` in `ml/bundle.py`

Read bundle.sha256 and compare it to the real hash. Raise BundleError if a file is missing or the hash is different. Otherwise build the encoder and the model again and return the Bundle.

<details><summary>Solution</summary>

```python
@staticmethod
def load(folder):
    folder = Path(folder)
    try:
        saved = (folder / "bundle.sha256").read_text().strip()
        real = Bundle.sha256(folder)
    except OSError:
        raise BundleError("bundle files are missing")
    if saved != real:
        raise BundleError("sha256 does not match, the bundle was changed")
    meta = json.loads((folder / "encoder.json").read_text(encoding="utf-8"))
    encoder = Encoder.from_dict(meta["encoder"])
    model = make_model(meta["kind"], len(encoder.mean), meta["hidden"] or 32)
    with np.load(folder / "model.npz", allow_pickle=False) as params:
        model.set_params(params)
    return Bundle(model, encoder, meta["threshold"], meta["info"])
```

</details>

## 6a.4 `UserRepository.add` in `data_access/repositories.py`

INSERT a user with a password hash and a role. Always use ? parameters.

<details><summary>Solution</summary>

```python
def add(self, name, password_hash, role="reception"):
    with LOCK, self.con:
        self.con.execute("INSERT INTO users(name, password_hash, role) VALUES (?, ?, ?)",
                         (name, password_hash, role))
```

</details>

## 6a.5 `UserRepository.get` in `data_access/repositories.py`

Return the user row with this name, or None.

<details><summary>Solution</summary>

```python
def get(self, name):
    return self.con.execute("SELECT * FROM users WHERE name = ?", (name,)).fetchone()
```

</details>

## 6a.6 `UserRepository.set_fails` in `data_access/repositories.py`

Save the number of wrong tries and the time the account is locked until.

<details><summary>Solution</summary>

```python
def set_fails(self, user_id, fails, locked_until=0):
    with LOCK, self.con:
        self.con.execute("UPDATE users SET fails = ?, locked_until = ? WHERE id = ?",
                         (fails, locked_until, user_id))
```

</details>

## 6a.7 `BookingRepository.add` in `data_access/repositories.py`

Save a scored booking: ref, arrival, lead time, nights (weekend + week), segment, deposit, the risk and who entered it. Return the new id.

<details><summary>Solution</summary>

```python
def add(self, b, prob, user_id=None):
    nights = b["stays_in_weekend_nights"] + b["stays_in_week_nights"]
    with LOCK, self.con:
        cur = self.con.execute(
            "INSERT INTO bookings(ref, arrival, lead_time, nights, segment, deposit,"
            " cancel_prob, user_id) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            (b.get("ref", ""), b["arrival_date"], b["lead_time"], nights,
             b["market_segment"], b["deposit_type"], prob, user_id))
    return cur.lastrowid
```

</details>

## 6a.8 `BookingRepository.by_date` in `data_access/repositories.py`

All bookings of one arrival day as dicts, highest risk first.

<details><summary>Solution</summary>

```python
def by_date(self, day):
    rows = self.con.execute("SELECT * FROM bookings WHERE arrival = ? "
                            "ORDER BY cancel_prob DESC", (day,)).fetchall()
    return [dict(r) for r in rows]
```

</details>

## 6a.9 `BookingRepository.forecast` in `data_access/repositories.py`

Return (number of bookings, sum of their risks) for a day. The sum of the risks is the expected number of cancellations.

<details><summary>Solution</summary>

```python
def forecast(self, day):
    # expected number of cancellations = sum of the risks
    row = self.con.execute("SELECT COUNT(*), SUM(cancel_prob) FROM bookings "
                           "WHERE arrival = ?", (day,)).fetchone()
    return row[0], row[1] or 0.0
```

</details>

## 6a.10 `RunRepository.add` in `data_access/repositories.py`

Save a training run and one row for each of its epochs, in one transaction. Return the run id.

<details><summary>Solution</summary>

```python
def add(self, model, test_auc, threshold, folder, history):
    with LOCK, self.con:
        cur = self.con.execute("INSERT INTO runs(model, test_auc, threshold, folder) "
                               "VALUES (?, ?, ?, ?)", (model, test_auc, threshold, folder))
        rows = [(cur.lastrowid, h["epoch"], h["train_loss"], h["val_loss"], h["val_auc"])
                for h in history]
        self.con.executemany("INSERT INTO epochs VALUES (?, ?, ?, ?, ?)", rows)
    return cur.lastrowid
```

</details>

## 6a.11 `RunRepository.all` in `data_access/repositories.py`

All runs as dicts, newest first.

<details><summary>Solution</summary>

```python
def all(self):
    return [dict(r) for r in self.con.execute("SELECT * FROM runs ORDER BY id DESC")]
```

</details>

## 6a.12 `hash_password` in `server/auth.py`

bcrypt hash of the password (with a new salt), as text.

<details><summary>Solution</summary>

```python
def hash_password(password):
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()
```

</details>

## 6a.13 `Auth.login` in `server/auth.py`

Return the user row, or None. Unknown user: None (but still spend the time of one bcrypt check). Locked user: None. Right password: reset the wrong tries. Wrong password: count it, and at max_fails lock the account for lock_minutes.

<details><summary>Solution</summary>

```python
def login(self, name, password, now=None):
    """Return the user row, or None."""
    now = now or time.time()
    user = self.users.get(name)
    if user is None:
        bcrypt.checkpw(b"x", DUMMY.encode())  # takes as long as a real check
        return None
    if user["locked_until"] > now:
        return None
    if bcrypt.checkpw(password.encode(), user["password_hash"].encode()):
        self.users.set_fails(user["id"], 0)
        return user
    fails = user["fails"] + 1
    if fails >= self.max_fails:
        self.users.set_fails(user["id"], 0, now + self.lock_seconds)
    else:
        self.users.set_fails(user["id"], fails)
    return None
```

</details>

[<- stage 5](stage_5.md) · [all stages](README.md) · [stage 6b ->](stage_6b.md)
