# Stage 5 - Threshold by cost, the reasons and the whole run (2 weeks)

## Before you start

- Read [`06_metrics_threshold.md`](../01_theory/06_metrics_threshold.md)
- Run the second half of [`02_examples/04_network_and_threshold.ipynb`](../02_examples/04_network_and_threshold.ipynb)
- Exercises `ex12`, `ex13`
- Lessons [`04_threshold_roc`](../../lessons/04_threshold_roc/LESSON.md) ·
  [`17_feature_weights`](../../lessons/17_feature_weights/LESSON.md)

## What you write

| File | Functions |
|---|---|
| `ml/evaluator.py` | `cost`, `best_threshold` |
| `ml/explainer.py` | `describe`, `Explainer.contributions`, `Explainer.reasons` |
| `ml/pipeline.py` | `simple_rule`, `prepare`, `train_run` |

`ml/compare.py` (random vs time split, each hotel alone) is ready - read it.

Step by step: [`06_solve/stage_5.md`](../06_solve/stage_5.md)

## Check

```bash
python -m pytest -v tests/test_cost.py tests/test_explainer.py tests/test_pipeline.py
python train.py logistic
python train.py mlp
```

Your `train.py mlp` should print close to:

```text
nobody cancels: acc 0.588
simple rule:    acc 0.595  f1 0.585
mlp: acc 0.779  auc 0.872  f1 0.693
threshold by cost: 0.86  acc 0.709
City Hotel   auc 0.876  cancel rate 0.439
Resort Hotel auc 0.866  cancel rate 0.351
```

(train.py also saves a bundle and a run in the database - that part needs stage 6a. Until then
it stops with NotImplementedError after printing the numbers. That is fine.)

## For your book (chapter "results")

| Model | Accuracy | AUC | F1 |
|---|---|---|---|
| nobody cancels | 58.8% | 0.5 | 0 |
| simple rule | 59.5% | - | 0.585 |
| logistic | 76.3% | 0.862 | 0.661 |
| network | 77.9% | 0.872 | 0.693 |

- The cost table and the chosen threshold, and what it means for the hotel.
- The random split vs. time split comparison (`python train.py compare`: 82.1% vs 76.7%), and the leak demo (99.4%).
- Three example bookings with their reasons. Is a reason a cause? (no - correlation)
- Does the model work for both hotels? `train.py` prints the AUC of each hotel (0.876 and 0.866)
  although their cancel rates differ (43.9% and 35.1%) - so it did not just learn "city = cancel".

## Done when

- [ ] 27 tests green (stages 1-5)
- [ ] test AUC at least 0.85 and +15 points over the rule - the targets of your proposal
