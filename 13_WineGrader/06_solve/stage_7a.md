# Stage 7a - The bundle, the grading service, the database

Build guide for this stage: [`04_build/stage_7a.md`](../04_build/stage_7a.md)

Run the tests of this stage from your project folder:

```bash
python -m pytest -v tests/test_bundle_grading.py tests/test_repositories.py
```

Try every function yourself first. Open the solution only after you tried and ran the test.

## 7a.1 `Bundle.load` in `ml/bundle.py`

All 4 files are there; the sha256 of every file equals meta; the feature names equal ours, in order; sizes, p, k, labels and weights make sense. Any problem -> BundleError.

<details><summary>Solution</summary>

```python
@classmethod
def load(cls, folder, features):
    folder = Path(folder)
    missing = [f for f in FILES + ["meta.json"] if not (folder / f).is_file()]
    if missing:
        raise BundleError(f"missing files: {', '.join(missing)}")
    meta = json.loads((folder / "meta.json").read_text(encoding="utf-8"))
    for f in FILES:
        if sha(folder / f) != meta.get("sha256", {}).get(f):
            raise BundleError(f"{f} was changed after training - refusing to load")
    train, scaler, model = (json.loads((folder / f).read_text(encoding="utf-8")) for f in FILES)
    if model.get("features") != list(features):
        raise BundleError("feature order mismatch - refusing to load")
    b = cls(train, scaler, model, meta)
    d = len(features)
    if b.X.shape != (len(b.y), d) or len(b.ids) != len(b.y) or len(model["weights"]) != d:
        raise BundleError("the sizes inside the bundle do not match")
    if len(b.scaler.a) != d or model["p"] not in (1, 2) or not 1 <= model["k"] <= len(b.y):
        raise BundleError("bad model settings")
    if not set(np.unique(b.y)) <= {0, 1, 2} or min(model["weights"]) < 0:
        raise BundleError("bad labels or weights")
    return b
```

</details>

## 7a.2 `check_wine` in `ml/grading.py`

A list of 12 real numbers (not bool, not NaN), each inside its range, is_red 0 or 1 -> a numpy array. Otherwise WineGraderError naming the value.

<details><summary>Solution</summary>

```python
def check_wine(values, cfg):
    if not isinstance(values, list) or len(values) != len(cfg.FEATURES):
        raise WineGraderError(f"a wine is {len(cfg.FEATURES)} numbers")
    wine = []
    for name, v in zip(cfg.FEATURES, values):
        if isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v):
            raise WineGraderError(f"{name} is not a number")
        low, high = cfg.RANGES[name]
        if not low <= v <= high:
            raise WineGraderError(f"{name} must be between {low} and {high}")
        wine.append(float(v))
    if wine[-1] not in (0.0, 1.0):
        raise WineGraderError("is_red must be 0 (white) or 1 (red)")
    return np.array(wine)
```

</details>

## 7a.3 `GradingService.grade` in `ml/grading.py`

Explain the wine; the 5 nearest as [wine id, grade name, distance, the 12 values back in lab units]; return grade, confidence, neighbours, model_version.

<details><summary>Solution</summary>

```python
def grade(self, values):
    pred = self.explain(values)
    neighbours = []
    for row, label, dist in pred.neighbours[:5]:
        raw = self.bundle.scaler.inverse(self.bundle.X[row])
        neighbours.append([int(self.bundle.ids[row]), self.cfg.GRADES[label], round(dist, 3),
                           [round(float(v), 4) for v in raw]])
    return {"grade": self.cfg.GRADES[pred.grade], "confidence": round(pred.confidence, 3),
            "neighbours": neighbours, "model_version": self.version}
```

</details>

## 7a.4 `GradingService.audit` in `ml/grading.py`

True when at least 3 of the 5 nearest wines have another grade than this wine's quality.

<details><summary>Solution</summary>

```python
def audit(self, values, quality):
    """A new wine is suspicious when most of its 5 nearest wines have another grade."""
    grade = to_grade(quality)
    near = [label for _, label, _ in self.explain(values).neighbours[:5]]
    return sum(label != grade for label in near) >= 3
```

</details>

## 7a.5 `EvaluationRepository.add` in `data_access/eval_repository.py`

Insert one evaluation row (settings may be missing -> NULL), then the non-zero cells of its confusion matrix. Return its id.

<details><summary>Solution</summary>

```python
def add(self, run, classifier, fold, result, settings=None, index_type=None, calcs=0.0):
    s = settings or {}
    eval_id = self.db.write(
        "INSERT INTO evaluations (ran_at, run, classifier, k, p, alpha, scaling, index_type, outer_fold, "
        "accuracy, macro_f1, recall_high, median_predict_ms, avg_distance_calcs) "
        "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
        (time.strftime("%Y-%m-%d %H:%M:%S"), run, classifier, s.get("k"), s.get("p"), s.get("alpha"),
         s.get("scaling"), index_type, fold, result["accuracy"], result["macro_f1"],
         result["recall_high"], result.get("ms", 0.0), calcs))
    cells = [(eval_id, GRADES[t], GRADES[p], n) for t, row in enumerate(result["confusion"])
             for p, n in enumerate(row) if n > 0]
    self.db.write_many("INSERT INTO confusion VALUES (?, ?, ?, ?)", cells)
    return eval_id
```

</details>

## 7a.6 `ServerRepository.take_pending` in `data_access/server_repository.py`

Read all the waiting wines, delete them (one DELETE with ? marks), parse the JSON wine. Return them.

<details><summary>Solution</summary>

```python
def take_pending(self):
    """Hand the waiting wines to the training station, once."""
    rows = self.db.read("SELECT id, key_name, wine, quality, flagged, at FROM pending_wines ORDER BY id")
    if rows:
        self.db.write(f"DELETE FROM pending_wines WHERE id IN ({', '.join('?' * len(rows))})",
                      [r["id"] for r in rows])
    for r in rows:
        r["wine"] = json.loads(r["wine"])
    return rows
```

</details>

[<- stage 6b](stage_6b.md) · [all stages](README.md) · [stage 7b ->](stage_7b.md)
