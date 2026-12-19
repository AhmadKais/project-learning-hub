# Stage 3 - Softmax regression with gradient descent (2 weeks)

## Before you start

- Read [`03_softmax_gd.md`](../01_theory/03_softmax_gd.md)
- Run the first half of [`02_examples/03_softmax_and_scores.ipynb`](../02_examples/03_softmax_and_scores.ipynb)
- Exercises `ex07`-`ex09`
- Lessons [`20_neurons_softmax`](../../lessons/20_neurons_softmax/LESSON.md),
  [`21_backprop_optimizers`](../../lessons/21_backprop_optimizers/LESSON.md),
  [`24_training_in_practice`](../../lessons/24_training_in_practice/LESSON.md)

## What you write

| File | Functions |
|---|---|
| `ml/softmax.py` | `features`, `softmax`, `SoftmaxGD.loss`, `backward`, `step`, `fit` |
| `ml/callbacks.py` | `EarlyStopping.on_epoch_end` |

Step by step: [`06_solve/stage_3.md`](../06_solve/stage_3.md)

## Check

```bash
python -m pytest -v tests/test_softmax.py
```

`test_softmax_grad` compares your `backward` with a numeric derivative: the gap must be below
1e-6. If it fails, check that you divide by n, and that you subtract 1 at the true class.

## For your book

- The model: z, W (2 × 3), b, softmax, cross-entropy.
- The derivation of `p − onehot(y)` and of dW, db.
- The gradient check: what it is and the gap you got.
- The callbacks (Observer pattern) and early stopping, with the learning curve.

## Done when

- [ ] 19 tests green
- [ ] the learning curve falls and early stopping keeps the best epoch
