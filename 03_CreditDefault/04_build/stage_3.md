# Stage 3 - Logistic regression from scratch (3 weeks)

## Before you start

- Read [`03_logistic_gd.md`](../01_theory/03_logistic_gd.md)
- Run [`02_examples/02_logistic_by_hand.ipynb`](../02_examples/02_logistic_by_hand.ipynb)
- Exercises `ex07`-`ex09`
- Lessons [`12_logistic_regression`](../../lessons/12_logistic_regression/LESSON.md),
  [`21_backprop_optimizers`](../../lessons/21_backprop_optimizers/LESSON.md)

## What you write

| File | Functions |
|---|---|
| `ml/models.py` | `sigmoid`, `Classifier.loss`, `step`, `error`, `LogisticGD.forward`, `backward` |
| `ml/metrics.py` | `auc` |
| `ml/trainer.py` | `train` |

Step by step: [`06_solve/stage_3.md`](../06_solve/stage_3.md)

## Check

```bash
python -m pytest -v tests/test_logistic.py
```

`test_gradients_logistic` compares your `backward` with a numeric derivative: the relative gap
must be below 1e-5 (the proposal's target), with and without class weights. If it fails, check the
`/ n`, the sign of `p − y`, and the `λ·w`.

`test_sklearn_match` trains your model and scikit-learn's on the same data: the AUC gap must be
below 0.01.

## For your book

- The model, the loss, and the derivation of `p − y` (one page is enough).
- The hand example of one step, and the same numbers from your code.
- The gradient check: what it is, and the gap you got.
- AUC: the pairs definition, the rank formula, the 4-customer example.

## Done when

- [ ] 19 tests green
- [ ] the gradient check passes (the stage's result in the proposal)
