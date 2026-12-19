# Stage 2 - Data analysis and reliability

Build guide for this stage: [`04_build/stage_2.md`](../04_build/stage_2.md)

Run the tests of this stage from your project folder:

```bash
python -m pytest -v tests/test_analysis.py
```

Try every function yourself first. Open the solution only after you tried and ran the test.

## 2.1 `outliers` in `ml/loader.py`

z = |X - column mean| / column std (+1e-12). Every cell with z > cfg.OUTLIER_STD -> (row, feature name, value). They are reported, never deleted.

<details><summary>Solution</summary>

```python
def outliers(X, cfg):
    z = np.abs(X - X.mean(axis=0)) / (X.std(axis=0) + 1e-12)
    rows, cols = np.nonzero(z > cfg.OUTLIER_STD)
    return [(int(r), cfg.FEATURES[c], float(X[r, c])) for r, c in zip(rows, cols)]
```

</details>

## 2.2 `correlations` in `ml/analysis.py`

For every column of X: the correlation with quality (np.corrcoef). Return an array.

<details><summary>Solution</summary>

```python
def correlations(X, quality):
    return np.array([np.corrcoef(X[:, i], quality)[0, 1] for i in range(X.shape[1])])
```

</details>

## 2.3 `WineRepository.duplicates` in `data_access/wine_repository.py`

One SQL query: how many wines have dup_of, and their percent of all the wines (rounded to 1 place). Return {"duplicates": n, "pct": p}.

<details><summary>Solution</summary>

```python
def duplicates(self):
    return self.db.read("SELECT COUNT(*) AS duplicates, "
                        "ROUND(100.0 * COUNT(*) / (SELECT COUNT(*) FROM wines), 1) AS pct "
                        "FROM wines WHERE dup_of IS NOT NULL")[0]
```

</details>

[<- stage 1](stage_1.md) · [all stages](README.md) · [stage 3 ->](stage_3.md)
