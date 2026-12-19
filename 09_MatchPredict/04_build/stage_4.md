# Stage 4 - Baselines, scores, calibration and tuning (2 weeks)

## Before you start

- Read [`04_scoring_probabilities.md`](../01_theory/04_scoring_probabilities.md) and [`05_tuning.md`](../01_theory/05_tuning.md)
- Run the rest of [`03_softmax_and_scores.ipynb`](../02_examples/03_softmax_and_scores.ipynb) and the
  first part of [`04_tuning_and_tournament.ipynb`](../02_examples/04_tuning_and_tournament.ipynb)
- Exercises `ex10`-`ex12`
- Lessons [`03_confusion_matrix_metrics`](../../lessons/03_confusion_matrix_metrics/LESSON.md) and
  [`14_svm_calibration`](../../lessons/14_svm_calibration/LESSON.md) (the calibration part)

## What you write

| File | Functions |
|---|---|
| `ml/models.py` | `FrequencyModel.fit`, `EloDrawModel.predict_proba` |
| `ml/evaluator.py` | `log_loss`, `brier`, `calibration`, `by_group` |
| `ml/tuning.py` | `grid_elo` |

Step by step: [`06_solve/stage_4.md`](../06_solve/stage_4.md)

## Check

```bash
python -m pytest -v tests/test_models_evaluator.py
python evaluate.py        # about 1.5 minutes
```

`reports/results.md` must show K = 40, H = 100, and on the test years: log loss **≤ 0.90** (the
solution: 0.873), accuracy **≥ 57%** (60.4%), and the softmax better than both baselines.

⚠️ Run `evaluate.py` when everything is chosen. Looking at the test years and then changing
something makes them validation years.

## For your book

- The three models (Strategy pattern) and the table against the baselines.
- Why log loss is the main score: the two Elo models have the same accuracy.
- The grid table and chart; why H matters most; K by importance lost.
- The calibration curve, and the tables by continent and friendly / tournament - with your
  explanation.

## Done when

- [ ] 26 tests green
- [ ] `reports/results.md` with all the targets met
