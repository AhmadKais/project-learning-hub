# Stage 6a - The model bundle, the database and passwords

Build guide for this stage: [`04_build/stage_6a.md`](../04_build/stage_6a.md)

Run the tests of this stage from your project folder:

```bash
python -m pytest -v tests/test_bundle.py tests/test_repositories.py
```

Try every function yourself first. Open the solution only after you tried and ran the test.

## 6a.1 `Bundle.save` in `ml/bundle.py`

mean.npy, faces.npy, W.npz (W, b, scale, values, total), thresholds.json (t_face, t_prob, names), then meta.json with the sha256 of each of the four files.

<details><summary>Solution</summary>

```python
def save(self, folder):
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    np.save(folder / "mean.npy", self.pca.mean)
    np.save(folder / "faces.npy", self.pca.faces)
    np.savez(folder / "W.npz", W=self.model.W, b=self.model.b, scale=self.pca.scale,
             values=self.pca.values, total=self.pca.total)
    with open(folder / "thresholds.json", "w", encoding="utf-8") as f:
        json.dump({"t_face": self.rule.t_face, "t_prob": self.rule.t_prob, "names": self.names}, f)
    meta = dict(self.meta, sha256={name: sha256(folder / name) for name in FILES})
    with open(folder / "meta.json", "w", encoding="utf-8") as f:
        json.dump(meta, f, indent=2)
```

</details>

## 6a.2 `Bundle.load` in `ml/bundle.py`

Every file must exist; every sha256 must match (else BundleError). Load without pickle, build the PCA, the model and the rule, and check that the sizes fit together.

<details><summary>Solution</summary>

```python
@staticmethod
def load(folder):
    folder = Path(folder)
    for name in FILES + ["meta.json"]:
        if not (folder / name).exists():
            raise BundleError(f"missing file {name}")
    meta = json.loads((folder / "meta.json").read_text(encoding="utf-8"))
    for name in FILES:
        if sha256(folder / name) != meta.get("sha256", {}).get(name):
            raise BundleError(f"{name} was changed - its sha256 does not match")
    t = json.loads((folder / "thresholds.json").read_text(encoding="utf-8"))
    w = np.load(folder / "W.npz", allow_pickle=False)
    pca = PCA(len(w["scale"]))
    pca.mean = np.load(folder / "mean.npy", allow_pickle=False)
    pca.faces = np.load(folder / "faces.npy", allow_pickle=False)
    pca.scale, pca.values, pca.total = w["scale"], w["values"], float(w["total"])
    model = SoftmaxClassifier(len(t["names"]))
    model.W, model.b = w["W"], w["b"]
    if pca.faces.shape[1] != model.W.shape[0] or model.W.shape[1] != len(t["names"]):
        raise BundleError("the sizes of the files do not fit together")
    return Bundle(pca, model, RejectRule(t["t_face"], t["t_prob"]), t["names"], meta)
```

</details>

## 6a.3 `RunRepository.compare_k` in `data_access/repositories.py`

The query of the proposal: k, the best val_acc and the number of runs for every k, by k.

<details><summary>Solution</summary>

```python
def compare_k(self):
    """The query of the proposal: the best validation accuracy for every k."""
    return self.db.read("SELECT k, MAX(val_acc) AS best_val_acc, COUNT(*) AS runs "
                        "FROM runs GROUP BY k ORDER BY k")
```

</details>

## 6a.4 `RequestRepository.add` in `data_access/repositories.py`

One row per identification: who asked, the result, confidence, error, model version, time. Never the image.

<details><summary>Solution</summary>

```python
def add(self, user_name, result, confidence, recon_error, model_version):
    return self.db.write("INSERT INTO requests (user_name, result, confidence, recon_error, model_version, "
                         "created_at) VALUES (?, ?, ?, ?, ?, ?)",
                         (user_name, result, confidence, recon_error, model_version, now()))
```

</details>

## 6a.5 `RequestRepository.results_by_day` in `data_access/repositories.py`

Per day: how many known, unknown, not_a_face and in total, the newest day first.

<details><summary>Solution</summary>

```python
def results_by_day(self):
    """How often each answer was given - 'unknown' too often means t_prob is too strict."""
    return self.db.read("SELECT substr(created_at, 1, 10) AS day, "
                        "SUM(result = 'unknown') AS unknown, SUM(result = 'not_a_face') AS not_a_face, "
                        "SUM(result NOT IN ('unknown', 'not_a_face')) AS known, COUNT(*) AS total "
                        "FROM requests GROUP BY day ORDER BY day DESC")
```

</details>

## 6a.6 `hash_password` in `server/auth.py`

A random salt (16 bytes in hex) unless one is given; PBKDF2-SHA256 with ROUNDS rounds. Return (salt, digest in hex).

<details><summary>Solution</summary>

```python
def hash_password(password, salt=None):
    salt = salt or secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), bytes.fromhex(salt), ROUNDS)
    return salt, digest.hex()
```

</details>

## 6a.7 `check_password` in `server/auth.py`

No user: do a dummy hash (the same time) and return False. Otherwise hash with the user's salt and compare with hmac.compare_digest.

<details><summary>Solution</summary>

```python
def check_password(user, password):
    """user = a row of the users table, or None (then a dummy check, so it takes the same time)."""
    if user is None:
        hash_password(password, "00" * 16)
        return False
    _, digest = hash_password(password, user["salt"])
    return hmac.compare_digest(digest, user["password_hash"])
```

</details>

[<- stage 5](stage_5.md) · [all stages](README.md) · [stage 6b ->](stage_6b.md)
