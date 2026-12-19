# Stage 4 - Tuning, strangers, the reject rule, bias (2 weeks)

## Before you start

- Read [`06_unknown_and_not_a_face.md`](../01_theory/06_unknown_and_not_a_face.md)
- Run the end of [`03_softmax_training.ipynb`](../02_examples/03_softmax_training.ipynb) and
  [`04_unknown_and_not_a_face.ipynb`](../02_examples/04_unknown_and_not_a_face.ipynb)
- Exercises `ex13`, `ex14`
- Lessons [`04_threshold_roc`](../../lessons/04_threshold_roc/LESSON.md) ·
  [`03_confusion_matrix_metrics`](../../lessons/03_confusion_matrix_metrics/LESSON.md) ·
  [`15_knn`](../../lessons/15_knn/LESSON.md)

## What you write

| File | Functions |
|---|---|
| `ml/evaluator.py` | `accuracy`, `per_person`, `rejection_rates` |
| `ml/reject.py` | `choose_t_face`, `choose_t_prob`, `RejectRule.decide` |
| `ml/tuning.py` | `train_one`, `grid_search` |
| `ml/pipeline.py` | `strangers` |

Step by step: [`06_solve/stage_4.md`](../06_solve/stage_4.md)

## Check

```bash
python -m pytest -v tests/test_reject.py tests/test_tuning.py
python tune.py        # 27 settings, about 35 s
python train.py       # the model, the thresholds, bundles/current
```

## For your book

- The tuning table and why many settings tie (one photo = 1.25%).
- The stranger experiment: 30 known, 5 + 5 strangers - and why the strangers must be people
  the model never saw.
- The trade-off curve and the table of t_prob; the chosen pair (0.88 known / 0.96 strangers).
- Per-person accuracy: who is hard (person_13, person_01) and why (look at their photos).

## Done when

- [ ] 32 tests green (stages 1-4)
