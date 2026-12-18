# Stage 5 - Callbacks, monitoring, tuning and the forest (2 weeks)

## Before you start

- Read [`05_callbacks_tuning_forest.md`](../01_theory/05_callbacks_tuning_forest.md)
- Run the second half of [`02_examples/03_logistic_from_scratch.ipynb`](../02_examples/03_logistic_from_scratch.ipynb)
- Exercises `ex11`, `ex12`
- Lessons [`24_training_in_practice`](../../lessons/24_training_in_practice/LESSON.md) ·
  [`13_trees_forests`](../../lessons/13_trees_forests/LESSON.md) ·
  [`03_confusion_matrix_metrics`](../../lessons/03_confusion_matrix_metrics/LESSON.md)

## What you write

| File | Functions |
|---|---|
| `phishguard/ml/evaluator.py` | `confusion`, `metrics`, `auc` |
| `phishguard/ml/callbacks.py` | `Checkpoint`, `EarlyStopping`, `ReduceLR` (`on_epoch_end`) |
| `phishguard/ml/trainer.py` | `Trainer.fit` |
| `phishguard/ml/tuning.py` | `domain_folds`, `cross_validate` |

The forest (`forest.py`) is scikit-learn behind the same face as your model (Strategy) - read it.

Step by step: [`06_solve/stage_5.md`](../06_solve/stage_5.md)

## Check

```bash
python -m pytest -v tests/test_callbacks.py tests/test_evaluator.py tests/test_tuning.py
python train.py           # both models, ~2 s; every epoch goes to run_metrics
python tune.py            # the grid of the proposal, ~40 s
```

## For your book

- The three callbacks: the rule and the reason for each, and the curves (loss, F1, the epoch
  where the lr was halved).
- The tuning tables (lr × reg, trees × depth) with mean ± std, and the values you chose.
- Gini by hand, and why the forest can learn what the line cannot.

## Done when

- [ ] 30 tests green (stages 1-5)
