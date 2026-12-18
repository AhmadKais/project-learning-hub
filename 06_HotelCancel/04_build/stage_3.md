# Stage 3 - Logistic regression from scratch (3 weeks)

## Before you start

- Read [`04_logistic.md`](../01_theory/04_logistic.md) - do the "one step by hand" table on paper
- Run [`02_examples/03_logistic_from_scratch.ipynb`](../02_examples/03_logistic_from_scratch.ipynb)
- Exercises `ex08` - `ex11`
- Lessons [`12_logistic_regression`](../../lessons/12_logistic_regression/LESSON.md) ·
  [`03_confusion_matrix_metrics`](../../lessons/03_confusion_matrix_metrics/LESSON.md)

## What you write

| File | Functions |
|---|---|
| `ml/models.py` | `sigmoid`, `Model.step`, `loss`, `get_params`, `set_params`, `LogisticGD.forward`, `backward` |
| `ml/evaluator.py` | `auc`, `confusion`, `metrics` |
| `ml/trainer.py` | `Trainer.run_epoch`, `Trainer.fit` |

Step by step: [`06_solve/stage_3.md`](../06_solve/stage_3.md)

## Check

```bash
python -m pytest -v tests/test_metrics.py tests/test_logistic.py
```

`test_gradients_match` is the **gradient check** from your proposal (relative gap < 1e-5).
If it fails, your `backward` has a mistake - do not continue until it is green.

## For your book

- The formulas of forward, loss and backward, and the one-step example with numbers.
- The gradient check: what it is and the gap you measured.
- A first result: AUC of the logistic model on validation (about 0.88).

## Done when

- [ ] 16 tests green (stages 1-3)
- [ ] you can derive `X.T @ (p - y) / N` on the board
