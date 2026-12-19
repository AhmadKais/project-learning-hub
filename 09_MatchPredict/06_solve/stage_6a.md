# Stage 6a - The bundle, the predictor, the database and the login

Build guide for this stage: [`04_build/stage_6a.md`](../04_build/stage_6a.md)

Run the tests of this stage from your project folder:

```bash
python -m pytest -v tests/test_bundle_predictor.py tests/test_repositories_auth.py
```

Try every function yourself first. Open the solution only after you tried and ran the test.

## 6a.1 `save_bundle` in `ml/bundle.py`

version = cfg.MODEL_VERSION + the time ("-%Y%m%d-%H%M%S"), new for every training. model.json = version, K, H, start, importance, W, b, the ratings (2 decimals) and the continents. meta.json = version, time, results and the sha256 of model.json.

<details><summary>Solution</summary>

```python
def save_bundle(folder, rater, net, cfg, continents, results=None):
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    version = cfg.MODEL_VERSION + time.strftime("-%Y%m%d-%H%M%S")   # new for every training
    model = {"model_version": version, "k": rater.k, "h": rater.h, "start": rater.start,
             "importance": rater.importance, "W": net.W.tolist(), "b": net.b.tolist(),
             "ratings": {t: round(r, 2) for t, r in sorted(rater.ratings.items())}, "continents": continents}
    (folder / "model.json").write_text(json.dumps(model), encoding="utf-8")
    meta = {"model_version": version, "created": time.strftime("%Y-%m-%d %H:%M"),
            "results": results or {}, "sha256": sha(folder / "model.json")}
    (folder / "meta.json").write_text(json.dumps(meta, indent=1), encoding="utf-8")
    return folder
```

</details>

## 6a.2 `load_bundle` in `ml/bundle.py`

Both files must exist; the sha256 of model.json must equal meta's; every needed key must be there; W is 2 x 3, b has 3, ratings is a non-empty dict. Any problem -> BundleError.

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
    missing = {"model_version", "k", "h", "start", "importance", "W", "b", "ratings"} - set(model)
    if missing:
        raise BundleError(f"missing in model.json: {', '.join(sorted(missing))}")
    if len(model["W"]) != 2 or any(len(row) != 3 for row in model["W"]) or len(model["b"]) != 3:
        raise BundleError("W must be 2 x 3 and b must have 3 numbers")
    if not isinstance(model["ratings"], dict) or not model["ratings"]:
        raise BundleError("no ratings")
    return model, meta
```

</details>

## 6a.3 `Predictor.probabilities` in `ml/predictor.py`

Both teams must be known (check). d = diff(home, away, neutral) -> the network's 3 probabilities as floats.

<details><summary>Solution</summary>

```python
def probabilities(self, home, away, neutral=True):
    self.check(home)
    self.check(away)
    d = self.rater.diff(home, away, neutral)
    return [float(p) for p in self.net.forward(features([d]))[0]]
```

</details>

## 6a.4 `Predictor.add_result` in `ml/predictor.py`

Both teams known; update the rater with a new Match. Return the 2 new ratings, rounded.

<details><summary>Solution</summary>

```python
def add_result(self, home, away, home_goals, away_goals, neutral, tournament="Friendly"):
    """A new match was played: the ratings learn from it (W and b only change in training)."""
    self.check(home)
    self.check(away)
    self.rater.update(Match("", home, away, home_goals, away_goals, tournament, neutral))
    return {home: round(self.rater.rating(home)), away: round(self.rater.rating(away))}
```

</details>

## 6a.5 `RatingRepository.top` in `data_access/repositories.py`

One query: every team's rating on its LAST date (a subquery with MAX(date)), the best first, LIMIT n.

<details><summary>Solution</summary>

```python
def top(self, n=10):
    return self.db.read("SELECT team, ROUND(rating) AS rating FROM ratings r "
                        "WHERE date = (SELECT MAX(date) FROM ratings WHERE team = r.team) "
                        "GROUP BY team ORDER BY rating DESC LIMIT ?", (n,))
```

</details>

## 6a.6 `UserRepository.fails_since` in `data_access/repositories.py`

Count the failed tries of the user newer than `since` AND after (by id) the last successful one.

<details><summary>Solution</summary>

```python
def fails_since(self, username, since):
    """Failed tries after the last success, newer than `since`."""
    rows = self.db.read("SELECT COUNT(*) AS n FROM login_attempts WHERE username = ? AND ok = 0 AND at > ? "
                        "AND id > COALESCE((SELECT MAX(id) FROM login_attempts WHERE username = ? AND ok = 1), 0)",
                        (username, since, username))
    return rows[0]["n"]
```

</details>

## 6a.7 `hash_password` in `server/auth.py`

A new random salt (16 bytes as hex) unless one is given; hashlib.scrypt(n=2**14, r=8, p=1). Return (salt, hex digest).

<details><summary>Solution</summary>

```python
def hash_password(password, salt=None):
    salt = salt or os.urandom(16).hex()
    digest = hashlib.scrypt(password.encode("utf-8"), salt=bytes.fromhex(salt), n=2 ** 14, r=8, p=1)
    return salt, digest.hex()
```

</details>

## 6a.8 `Auth.login` in `server/auth.py`

Locked -> (None, "locked"). Hash with the user's salt (an unknown user uses a dummy hash so the time is the same); compare with hmac.compare_digest; log the try. Wrong -> (None, "wrong"). Right -> a new token that lives TOKEN_MINUTES -> (token, role).

<details><summary>Solution</summary>

```python
def login(self, username, password):
    """Return (token, role), or (None, reason)."""
    if self.locked(username):
        return None, "locked"
    user = self.users.find(username)
    salt, stored = (user["salt"], user["pw_hash"]) if user else self.dummy   # the same work for a wrong name
    ok = hmac.compare_digest(hash_password(password, salt)[1], stored) and user is not None
    self.users.log_attempt(username, ok, self.clock())
    if not ok:
        return None, "wrong"
    token = secrets.token_urlsafe(24)
    with self.lock:
        self.tokens[token] = (username, user["role"], self.clock() + self.cfg.TOKEN_MINUTES * 60)
    return token, user["role"]
```

</details>

## 6a.9 `Auth.who` in `server/auth.py`

(name, role) of a token that has not expired; an old token is deleted. Anything else -> None.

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
