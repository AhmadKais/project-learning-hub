# Stage 4 - Logistic regression from scratch (3 weeks)

## Before you start

- Read [`04_logistic.md`](../01_theory/04_logistic.md) - do the one-step table on paper
- Run the first half of [`02_examples/03_logistic_from_scratch.ipynb`](../02_examples/03_logistic_from_scratch.ipynb)
- Exercises `ex08` - `ex10`
- Lessons [`12_logistic_regression`](../../lessons/12_logistic_regression/LESSON.md) ·
  [`00_math_toolkit`](../../lessons/00_math_toolkit/LESSON.md)

## What you write

| File | Functions |
|---|---|
| `phishguard/ml/logistic.py` | `sigmoid`, `predict_proba`, `loss`, `gradients`, `update`, `train_epoch` |

Step by step: [`06_solve/stage_4.md`](../06_solve/stage_4.md)

## Check

```bash
python -m pytest -v tests/test_logistic.py
```

The two checks of your proposal: `test_gradient_check` (relative gap < 1e-5) and
`test_same_accuracy_as_sklearn` (gap < 0.01). Do not go on until both are green.

## For your book

- Forward, loss, backward, update - the formulas and the one-step example.
- Why log-loss is convex and what that guarantees.
- The gradient check: what it is and the gap you measured.

## Done when

- [ ] 22 tests green (stages 1-4)
- [ ] you can derive "error times input" on the board
