# Stage 6 - The threshold, the 5-fold comparison and the bundle

Build guide for this stage: [`04_build/stage_6.md`](../04_build/stage_6.md)

Run the tests of this stage from your project folder:

```bash
python -m pytest -v tests/test_threshold.py tests/test_comparator.py tests/test_bundle.py
```

Try every function yourself first. Open the solution only after you tried and ran the test.

## 6.1 `ThresholdSelector.choose` in `model/threshold.py`

On the VALIDATION part try t = 0.50, 0.51 ... 0.99 and keep the one with the highest recall among those with precision >= floor. If no t reaches the floor, take the t with the highest precision and say so in "rule".

<details><summary>Solution</summary>

```python
def choose(self, y, p):
    """Use the VALIDATION part only. Returns a dict that goes into threshold.json."""
    best = None
    for t in np.round(np.arange(0.50, 1.00, 0.01), 2):
        precision, recall = precision_recall(y, p, t)
        if precision >= self.floor and (best is None or recall > best[2]):
            best = (float(t), precision, recall)
    rule = f"highest recall subject to precision >= {self.floor}"
    if best is None:  # the floor cannot be reached: take the most precise threshold
        rule = "floor not reached - highest precision"
        best = max(((float(t), *precision_recall(y, p, t))
                    for t in np.round(np.arange(0.50, 1.00, 0.01), 2)),
                   key=lambda r: (r[1], r[2]))
    return {"threshold": best[0], "precision_at_threshold": best[1],
            "recall_at_threshold": best[2], "rule": rule, "chosen_on": "validation split only"}
```

</details>

## 6.2 `stratified_folds` in `model/comparator.py`

Give every row a fold number 0..k-1 so that every fold has the same share of spam (shuffle each class, then number them 0,1,2..k-1,0,1..). Return k pairs (train rows, test rows).

<details><summary>Solution</summary>

```python
def stratified_folds(y, k=5, seed=42):
    """k parts with the same share of spam; each part is the test once."""
    rng = np.random.default_rng(seed)
    fold = np.zeros(len(y), dtype=int)
    for c in (0, 1):
        idx = rng.permutation(np.where(y == c)[0])
        fold[idx] = np.arange(len(idx)) % k
    return [(np.where(fold != i)[0], np.where(fold == i)[0]) for i in range(k)]
```

</details>

## 6.3 `ModelComparator.cross_validate` in `model/comparator.py`

For every fold call run_fold and collect precision, recall, f1 and auc of every model. Return {model: {metric: [mean, std]}}. Call on_fold(k, result) after every fold if it is given.

<details><summary>Solution</summary>

```python
def cross_validate(self, texts, y, names=("naive_bayes", "logreg"), params=None,
                   vocab_size=None, on_fold=None):
    params = params or self.cfg["models"]
    vocab_size = vocab_size or self.cfg["features"]["vocab_size"]
    msgs = [parse(t) for t in texts]
    scores = {name: {m: [] for m in METRICS} for name in names}
    for k, (train, test) in enumerate(stratified_folds(y, self.folds)):
        fold = self.run_fold(msgs, y, train, test, names, params, vocab_size)
        for name in names:
            for m in METRICS:
                scores[name][m].append(fold[name][m])
        if on_fold:
            on_fold(k + 1, fold)
    return {name: {m: [float(np.mean(v)), float(np.std(v))] for m, v in s.items()}
            for name, s in scores.items()}
```

</details>

## 6.4 `checksum` in `model/bundle.py`

One sha256 over all the files in the FILES order: name, a 0 byte, then the text as utf-8.

<details><summary>Solution</summary>

```python
def checksum(files):
    """files: {name: text}. One sha256 over all files in a fixed order."""
    h = hashlib.sha256()
    for name in FILES:
        h.update(name.encode() + b"\0" + files[name].encode("utf-8"))
    return h.hexdigest()
```

</details>

## 6.5 `ModelBundle.from_files` in `model/bundle.py`

Refuse (BundleError) when a file is missing, when the checksum does not match, when the hand features are not the ones in the code, or when the vector size is wrong. Otherwise build the features, the two models and the bundle.

<details><summary>Solution</summary>

```python
@staticmethod
def from_files(files, tokenizer):
    missing = [n for n in FILES + ["checksum.txt"] if n not in files]
    if missing:
        raise BundleError(f"missing files: {missing}")
    if checksum(files) != files["checksum.txt"].strip():
        raise BundleError("checksum does not match - the bundle was changed")
    names = json.loads(files["features.json"])
    if names["handcrafted"] != HAND_NAMES:
        raise BundleError("the hand features in the bundle are not the ones in the code")
    fe = FeatureEngineer.from_dict(json.loads(files["vectorizer.json"]), tokenizer)
    if len(fe.vocab) + len(HAND_NAMES) != names["total_dim"]:
        raise BundleError("vector size does not match features.json")
    nb = NBClassifier.from_dict(json.loads(files["nb_model.json"]))
    lr = LogRegClassifier.from_dict(json.loads(files["logreg_model.json"]))
    return ModelBundle(fe, nb, lr, json.loads(files["threshold.json"]),
                       json.loads(files["metrics.json"]), files["version.txt"], names["main"])
```

</details>

## 6.6 `Explainer.top_reasons` in `model/explainer.py`

contribution = the feature value * the model weight. Return the k features with the biggest |contribution| (not 0) as {"token", "weight"} with the weight rounded to 2 digits.

<details><summary>Solution</summary>

```python
def top_reasons(self, msg, k=5):
    x = self.features.transform([msg]).toarray()[0]
    contrib = x * self.model.weights()  # NB: x * log-odds, LogReg: x * w
    order = [j for j in np.argsort(-np.abs(contrib)) if contrib[j] != 0][:k]
    return [{"token": self.names[j], "weight": round(float(contrib[j]), 2)} for j in order]
```

</details>

## 6.7 `SpamFilter.check` in `model/spam_filter.py`

parse -> features -> P(spam) of the main model -> spam when p >= threshold -> the top 5 reasons. Measure the time in ms and return a Verdict.

<details><summary>Solution</summary>

```python
def check(self, text):
    start = time.perf_counter()
    msg = parse(text)
    p = float(self.model.predict_proba(self.bundle.features.transform([msg]))[0])
    t = self.bundle.threshold["threshold"]
    verdict = "spam" if p >= t else "ham"
    reasons = self.explainer.top_reasons(msg)
    ms = (time.perf_counter() - start) * 1000
    return Verdict(verdict, round(p, 4), t, self.model.name, self.bundle.version, reasons,
                   sentence(verdict, reasons), round(ms, 1))
```

</details>

[<- stage 5](stage_5.md) · [all stages](README.md) · [stage 7a ->](stage_7a.md)
