# Stage 6 - The threshold, 5-fold CV and the bundle (1 week)

## Before you start

- Read [`06_metrics_threshold_cv.md`](../01_theory/06_metrics_threshold_cv.md)
- Run the second half of [`02_examples/04_logreg_threshold_cv.ipynb`](../02_examples/04_logreg_threshold_cv.ipynb)
- Exercises `ex13` - `ex14`
- Lesson [`04_threshold_roc`](../../lessons/04_threshold_roc/LESSON.md)

## What you write

| File | Functions |
|---|---|
| `model/threshold.py` | `ThresholdSelector.choose` |
| `model/comparator.py` | `stratified_folds`, `ModelComparator.cross_validate` |
| `model/bundle.py` | `checksum`, `ModelBundle.from_files` |
| `model/explainer.py` | `Explainer.top_reasons` |
| `model/spam_filter.py` | `SpamFilter.check` |

Step by step: [`06_solve/stage_6.md`](../06_solve/stage_6.md)

## Check

```bash
python -m pytest -v tests/test_threshold.py tests/test_comparator.py tests/test_bundle.py
python train.py          # both models, CV, the threshold, writes bundle/  (~8 s)
python tune.py           # the grid search (~1.5 min) - copy the best values into config.yaml
```

## For your book

- The threshold rule and the table of t / precision / recall on validation.
- The 5-fold table with mean ± std for both models, and your conclusion.
- The tuning table (21 settings) and the values you chose.
- The bundle: the 8 files, the checksum, and the demo: change one number in threshold.json
  and show that loading is refused.

## Done when

- [ ] 39 tests green (stages 1-6)
- [ ] `bundle/` exists and `threshold.json` says "chosen_on": "validation split only"
