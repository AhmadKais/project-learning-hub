# Stage 2 - The features (2 weeks)

## Before you start

- Read [`02_features.md`](../01_theory/02_features.md)
- Run all of [`02_examples/01_data_and_features.ipynb`](../02_examples/01_data_and_features.ipynb)
- Exercises `ex04`-`ex06`
- Lesson [`02_feature_scaling`](../../lessons/02_feature_scaling/LESSON.md)

## What you write

| File | Functions |
|---|---|
| `ml/preprocess.py` | `signed_log`, `Preprocessor.raw_features`, `fit`, `transform`, `split` |

Step by step: [`06_solve/stage_2.md`](../06_solve/stage_2.md)

## Check

```bash
python -m pytest -v tests/test_preprocessor.py
```

`test_signed_log_keeps_credits_negative` is the proposal's `test_preprocessor`: −9 must give
−2.303, not NaN. `test_scaling_comes_from_train_only` fits on half the rows: their mean must be 0,
the other half's must not.

## For your book

- The features table: all 26 names, where each comes from, and why (signed log, one-hot, number).
- The signed log with a small table of values - including a negative bill.
- The three trend features and why a line needs them.
- The split 70 / 15 / 15 with seed 42, and why the scaling is fitted on train only.

## Done when

- [ ] 13 tests green
- [ ] milestone of the proposal (end of week 4): log, one-hot, scaling
