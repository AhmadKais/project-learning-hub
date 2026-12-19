# Stage 4 - k-NN, the baselines, the scores, the folds

Build guide for this stage: [`04_build/stage_4.md`](../04_build/stage_4.md)

Run the tests of this stage from your project folder:

```bash
python -m pytest -v tests/test_knn.py
```

Try every function yourself first. Open the solution only after you tried and ran the test.

## 4.1 `vote` in `ml/knn.py`

Every neighbour adds 1 / (d + 1e-9) / prior[label] ** alpha to its grade. The best score wins; a tie goes to the grade of the nearest neighbour if it is in the tie. Return (grade, best score / all scores).

<details><summary>Solution</summary>

```python
def vote(dists, labels, prior, alpha, classes=3):
    score = np.zeros(classes)
    for d, label in zip(dists, labels):
        score[label] += 1.0 / (d + 1e-9) / prior[label] ** alpha
    tied = np.flatnonzero(score == score.max())
    best = labels[0] if labels[0] in tied else tied[0]   # a tie goes to the nearest wine
    return int(best), float(score[best] / score.sum())
```

</details>

## 4.2 `KNNClassifier.fit` in `ml/knn.py`

Keep y; prior = the share of every grade; weights = ones if None; build the index (make_index) on X with the weights and p.

<details><summary>Solution</summary>

```python
def fit(self, X, y):
    self.y = np.asarray(y)
    self.prior = np.bincount(self.y, minlength=3) / len(self.y)
    w = np.ones(X.shape[1]) if self.weights is None else np.asarray(self.weights, dtype=float)
    self.index = make_index(self.index_name, self.leaf).build(X, w, self.p)
    return self
```

</details>

## 4.3 `KNNClassifier.explain` in `ml/knn.py`

query the k nearest; distance = powered ** (1 / p); labels; vote. Return Prediction(grade, confidence, ((row, label, distance), ...)).

<details><summary>Solution</summary>

```python
def explain(self, v):
    pairs = self.index.query(v, self.k)
    dists = [d ** (1 / self.p) for d, _ in pairs]
    labels = [int(self.y[r]) for _, r in pairs]
    grade, confidence = vote(dists, labels, self.prior, self.alpha)
    neighbours = tuple((r, label, d) for (_, r), label, d in zip(pairs, labels, dists))
    return Prediction(grade, confidence, neighbours)
```

</details>

## 4.4 `CentroidClassifier.fit` in `ml/baselines.py`

The mean wine of every grade.

<details><summary>Solution</summary>

```python
def fit(self, X, y):
    self.centres = np.array([X[y == c].mean(axis=0) for c in range(3)])
    return self
```

</details>

## 4.5 `CentroidClassifier.predict` in `ml/baselines.py`

For every wine: the grade whose mean is nearest (squared Euclidean).

<details><summary>Solution</summary>

```python
def predict(self, X):
    d = ((X[:, None, :] - self.centres[None, :, :]) ** 2).sum(axis=2)
    return d.argmin(axis=1)
```

</details>

## 4.6 `confusion` in `ml/scores.py`

A 3 x 3 matrix: row = the true grade, column = the predicted one (np.add.at).

<details><summary>Solution</summary>

```python
def confusion(y_true, y_pred, classes=3):
    cm = np.zeros((classes, classes), dtype=int)
    np.add.at(cm, (y_true, y_pred), 1)
    return cm  # rows: the true grade, columns: the predicted grade
```

</details>

## 4.7 `per_class` in `ml/scores.py`

From the matrix: precision = diagonal / column sums, recall = diagonal / row sums, F1 = 2PR / (P + R); 0 where a sum is 0.

<details><summary>Solution</summary>

```python
def per_class(cm):
    tp = np.diag(cm).astype(float)
    precision = tp / np.maximum(cm.sum(axis=0), 1)
    recall = tp / np.maximum(cm.sum(axis=1), 1)
    f1 = np.where(precision + recall > 0, 2 * precision * recall / np.maximum(precision + recall, 1e-12), 0)
    return precision, recall, f1
```

</details>

## 4.8 `stratified_kfold` in `ml/folds.py`

For every grade: shuffle its rows with the seed and deal them to the folds one by one (0, 1, 2, 3, 4, 0, ...). Return [(train rows, test rows)] for every fold.

<details><summary>Solution</summary>

```python
def stratified_kfold(y, folds, seed):
    rng = np.random.default_rng(seed)
    fold_of = np.zeros(len(y), dtype=int)
    for c in np.unique(y):
        rows = rng.permutation(np.flatnonzero(y == c))
        fold_of[rows] = np.arange(len(rows)) % folds   # deal the cards one by one
    return [(np.flatnonzero(fold_of != f), np.flatnonzero(fold_of == f)) for f in range(folds)]
```

</details>

## 4.9 `stratified_holdout` in `ml/folds.py`

For every grade: shuffle with the seed; the first round(n * part) rows go to validation. Return (train rows, validation rows), both sorted.

<details><summary>Solution</summary>

```python
def stratified_holdout(y, part, seed):
    rng = np.random.default_rng(seed)
    val = []
    for c in np.unique(y):
        rows = rng.permutation(np.flatnonzero(y == c))
        val.extend(rows[:round(len(rows) * part)])
    val = np.sort(np.array(val))
    return np.setdiff1d(np.arange(len(y)), val), val
```

</details>

[<- stage 3](stage_3.md) · [all stages](README.md) · [stage 5 ->](stage_5.md)
