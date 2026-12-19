# Stage 3 - Scaling, distance and the linear search (2 weeks)

## Before you start

- Read [`02_scaling_and_distance.md`](../01_theory/02_scaling_and_distance.md) - do the hand examples
- Run the first part of [`02_examples/02_scaling_and_knn.ipynb`](../02_examples/02_scaling_and_knn.ipynb)
- Exercises `ex03` - `ex05`
- Lesson [`02_feature_scaling`](../../lessons/02_feature_scaling/LESSON.md) · [`08_vectors_cosine`](../../lessons/08_vectors_cosine/LESSON.md)

## What you write

| File | Functions |
|---|---|
| `ml/scaler.py` | `StandardScaler.fit`, `transform`, `inverse`, `MinMaxScaler.fit` |
| `ml/metrics.py` | `weighted_minkowski`, `powered`, `powered_matrix` |
| `ml/index.py` | `LinearIndex.query` |

## Check

```bash
python -m pytest -v tests/test_scaling_distance.py
```

`test_fit_on_train_only` is the "no leakage" check of the proposal. `test_linear_index_nearest_first`
checks the tie rule: equal distances - the smaller row first (a **stable** sort). The k-d tree in
stage 5 must give exactly this order.

## For your book

- The Minkowski formula, p = 1 and p = 2, a weight of 0; the hand example.
- Why the root can be skipped when ranking.
- The table of feature ranges, and why raw values give "a distance of total SO2".
- z-score against min-max; the chlorides example.
- The rule: the scaler learns from the training part only.

## Done when

- [ ] 20 tests green (stages 1-3)
