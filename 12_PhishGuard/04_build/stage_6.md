# Stage 6 - The threshold, the explanation and the bundle (2 weeks)

## Before you start

- Read [`06_threshold_metrics.md`](../01_theory/06_threshold_metrics.md)
- Run [`02_examples/04_forest_and_threshold.ipynb`](../02_examples/04_forest_and_threshold.ipynb)
- Exercises `ex13`, `ex14`
- Lessons [`04_threshold_roc`](../../lessons/04_threshold_roc/LESSON.md) ·
  [`17_feature_weights`](../../lessons/17_feature_weights/LESSON.md)

## What you write

| File | Functions |
|---|---|
| `phishguard/ml/evaluator.py` | `choose_threshold` |
| `phishguard/ml/explainer.py` | `reason_text`, `Explainer.explain` |
| `phishguard/ml/bundle.py` | `digest`, `Bundle.from_files` |
| `phishguard/ml/predictor.py` | `Predictor.scan` |

Step by step: [`06_solve/stage_6.md`](../06_solve/stage_6.md)

## Check

```bash
python -m pytest -v tests/test_threshold.py tests/test_bundle.py tests/test_predictor.py
python train.py           # writes bundle/: model.json, features.json, scaler.json, meta.json
```

## For your book

- The PR curve with the chosen point, and the table of t / precision / recall.
- The policy in one sentence and why it is not "maximise F1".
- The bundle contract: the 4 files, the sha256, the code version, the feature order - and the
  three demos (change a weight, swap two features, another code version): all refused.

## Done when

- [ ] 42 tests green (stages 1-6)
