# Stage 6 - The threshold, the explanation and the model bundle

Build guide for this stage: [`04_build/stage_6.md`](../04_build/stage_6.md)

Run the tests of this stage from your project folder:

```bash
python -m pytest -v tests/test_threshold.py tests/test_bundle.py tests/test_predictor.py
```

Try every function yourself first. Open the solution only after you tried and ran the test.

## 6.1 `choose_threshold` in `phishguard/ml/evaluator.py`

The LOWEST t in THRESHOLDS whose precision on validation is at least the floor. None reaches it -> 1.0.

<details><summary>Solution</summary>

```python
def choose_threshold(y, p, floor=0.90):
    """The LOWEST t whose precision on validation is at least the floor (stated policy)."""
    for t in THRESHOLDS:
        if metrics(y, p, t)["precision"] >= floor:
            return float(t)
    return 1.0
```

</details>

## 6.2 `reason_text` in `phishguard/ml/explainer.py`

The feature's own text when it raises the risk with a high value; otherwise "<name> is higher/lower than usual (raises/lowers the risk)".

<details><summary>Solution</summary>

```python
def reason_text(name, value, contribution):
    """value is the SCALED value: > 0 means more than an average URL, < 0 less."""
    pretty = name.replace("_", " ")
    if contribution > 0 and value > 0:
        return TEXTS[name]  # the normal case: "the address uses an IP number..."
    level = "higher" if value > 0 else "lower"
    effect = "raises" if contribution > 0 else "lowers"
    return f"{pretty} is {level} than usual ({effect} the risk)"
```

</details>

## 6.3 `Explainer.explain` in `phishguard/ml/explainer.py`

contribution = w * scaled value. Return the k features with the biggest |contribution| as {"feature", "contribution" (3 digits), "text"}.

<details><summary>Solution</summary>

```python
def explain(self, scaled_row, k=3):
    contrib = self.model.contributions(scaled_row)
    reasons = []
    for j in np.argsort(-np.abs(contrib))[:k]:
        name = FEATURE_NAMES[j]
        reasons.append({"feature": name, "contribution": round(float(contrib[j]), 3),
                        "text": reason_text(name, scaled_row[j], contrib[j])})
    return reasons
```

</details>

## 6.4 `digest` in `phishguard/ml/bundle.py`

One sha256 over model.json, features.json and scaler.json in this order: the name, a 0 byte, the text as utf-8.

<details><summary>Solution</summary>

```python
def digest(files):
    h = hashlib.sha256()
    for name in FILES:
        h.update(name.encode() + b"\0" + files[name].encode("utf-8"))
    return h.hexdigest()
```

</details>

## 6.5 `Bundle.from_files` in `phishguard/ml/bundle.py`

Refuse (BundleError) a missing file, another code_version, feature names in another order, or a sha256 that does not match. Then build the model, the scaler and the bundle.

<details><summary>Solution</summary>

```python
@staticmethod
def from_files(files, code_version):
    for name in FILES + ["meta.json"]:
        if name not in files:
            raise BundleError(f"{name} is missing")
    meta = json.loads(files["meta.json"])
    if meta.get("code_version") != code_version:
        raise BundleError("the model was built by a different code version")
    if json.loads(files["features.json"]) != FEATURE_NAMES:  # names AND order
        raise BundleError("feature contract mismatch - refusing to load")
    if digest(files) != meta.get("sha256"):
        raise BundleError("a model file was modified")
    model = json.loads(files["model.json"])
    return Bundle(LogisticRegression.from_dict(model), Scaler.from_dict(json.loads(files["scaler.json"])),
                  model["threshold"], meta)
```

</details>

## 6.6 `Predictor.scan` in `phishguard/ml/predictor.py`

extract -> scale -> p -> "suspicious" when p >= threshold -> the 3 reasons -> a ScanResult with the raw values, the contributions and the time in ms.

<details><summary>Solution</summary>

```python
def scan(self, url):
    start = time.perf_counter()
    parts, raw = self.extractor.extract(url)  # raises PhishGuardError for a bad address
    x = self.bundle.scaler.transform([raw])[0]
    p = float(self.bundle.model.predict_proba(x[None, :])[0])
    t = self.bundle.threshold
    contrib = self.bundle.model.contributions(x)
    return ScanResult(
        url=url, host=parts.host, verdict="suspicious" if p >= t else "safe",
        probability=round(p, 4), threshold=t, model_version=self.bundle.meta["version"],
        reasons=self.explainer.explain(x), raw_values=dict(zip(FEATURE_NAMES, raw)),
        contributions={n: round(float(c), 4) for n, c in zip(FEATURE_NAMES, contrib)},
        elapsed_ms=round((time.perf_counter() - start) * 1000, 2))
```

</details>

[<- stage 5](stage_5.md) · [all stages](README.md) · [stage 7a ->](stage_7a.md)
