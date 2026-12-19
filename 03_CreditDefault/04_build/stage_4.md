# Stage 4 - The threshold, callbacks and tuning (2 weeks)

## Before you start

- Read [`04_threshold_and_tuning.md`](../01_theory/04_threshold_and_tuning.md)
- Run [`02_examples/03_threshold_and_cost.ipynb`](../02_examples/03_threshold_and_cost.ipynb)
- Exercises `ex10`-`ex12`
- Lessons [`03_confusion_matrix_metrics`](../../lessons/03_confusion_matrix_metrics/LESSON.md),
  [`04_threshold_roc`](../../lessons/04_threshold_roc/LESSON.md),
  [`24_training_in_practice`](../../lessons/24_training_in_practice/LESSON.md)

## What you write

| File | Functions |
|---|---|
| `ml/metrics.py` | `confusion`, `precision_recall`, `roc_curve` |
| `ml/threshold.py` | `ThresholdPicker.cost`, `pick` |
| `ml/callbacks.py` | `EarlyStopping.on_epoch_end` |
| `ml/tuning.py` | `grid_logistic` |

Step by step: [`06_solve/stage_4.md`](../06_solve/stage_4.md)

## Check

```bash
python -m pytest -v tests/test_threshold_callbacks.py
```

`test_threshold` is the five customers of the chapter, worked by hand: costs 40, 40, 80, 70, and
the pick is 0.3 (a tie goes to the higher threshold).

`evaluate.py` needs the network too - run it after stage 5.

## For your book

- Precision, recall, the confusion table, and why 0.5 is the wrong threshold here.
- The cost formula, the cost curve, and the threshold for other prices (20, 50, 100, 1,000).
- The callbacks (Observer pattern): HistoryLogger, EarlyStopping (on the validation loss - say
  why not on AUC), LiveChart.
- The tuning table for lr and λ.

## Done when

- [ ] 25 tests green
- [ ] milestone of the proposal (end of week 9): callbacks, tuning, threshold
