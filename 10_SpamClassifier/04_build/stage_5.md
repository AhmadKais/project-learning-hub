# Stage 5 - Logistic regression, callbacks and metrics (2 weeks)

## Before you start

- Read [`05_logistic.md`](../01_theory/05_logistic.md) - do the "one step by hand" table
- Run the first half of [`02_examples/04_logreg_threshold_cv.ipynb`](../02_examples/04_logreg_threshold_cv.ipynb)
- Exercises `ex11` - `ex12`
- Lessons [`12_logistic_regression`](../../lessons/12_logistic_regression/LESSON.md) ·
  [`03_confusion_matrix_metrics`](../../lessons/03_confusion_matrix_metrics/LESSON.md) ·
  [`24_training_in_practice`](../../lessons/24_training_in_practice/LESSON.md)

## What you write

| File | Functions |
|---|---|
| `model/metrics.py` | `confusion`, `precision_recall`, `auc` |
| `model/logreg.py` | `forward`, `loss`, `backward`, `step`, `fit` |
| `model/callbacks.py` | `Checkpoint.on_epoch_end`, `EarlyStopping.on_epoch_end` |

Step by step: [`06_solve/stage_5.md`](../06_solve/stage_5.md)

## Check

```bash
python -m pytest -v tests/test_metrics.py tests/test_logreg.py
```

`test_gradient_check` compares `backward` with the numeric gradient (gap < 1e-6). Do not go
on until it is green.

## For your book

- forward / loss / backward / step with the one-step example.
- The gradient check and the gap you measured.
- The loss curve (train and validation) and the epoch where early stopping stopped.
- The callbacks as a class diagram (Observer).

## Done when

- [ ] 29 tests green (stages 1-5)
- [ ] you can derive `dw = X.T @ (p - y) / n` on the board
