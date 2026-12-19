# Stage 4 - k-NN, the baselines, the scores, the folds (3 weeks)

## Before you start

- Read [`03_knn_vote_and_imbalance.md`](../01_theory/03_knn_vote_and_imbalance.md) and the first half of [`05_honest_evaluation.md`](../01_theory/05_honest_evaluation.md)
- Finish [`02_examples/02_scaling_and_knn.ipynb`](../02_examples/02_scaling_and_knn.ipynb)
- Exercises `ex06` - `ex09`
- Lessons [`15_knn`](../../lessons/15_knn/LESSON.md) · [`03_confusion_matrix_metrics`](../../lessons/03_confusion_matrix_metrics/LESSON.md) · [`05_cross_validation_leakage`](../../lessons/05_cross_validation_leakage/LESSON.md)

## What you write

| File | Functions |
|---|---|
| `ml/knn.py` | `vote`, `KNNClassifier.fit`, `KNNClassifier.explain` |
| `ml/baselines.py` | `CentroidClassifier.fit`, `predict` |
| `ml/scores.py` | `confusion`, `per_class` |
| `ml/folds.py` | `stratified_kfold`, `stratified_holdout` |

## Check

```bash
python -m pytest -v tests/test_knn.py
```

`test_same_as_sklearn` is the check of the proposal: with alpha = 0 and all weights 1 your
k-NN gives **exactly** the predictions of scikit-learn's `KNeighborsClassifier(weights="distance")`.
scikit-learn is used only to check, never in the model.

## For your book

- The vote table (k = 3) and the confidence.
- alpha: the formula, the tie example, the table of recall per grade for alpha 0 / 0.5 / 1.
- The tie rule and why the same input must give the same answer.
- Precision, recall, F1 and macro-F1 by hand; why "always medium" gets 0.20.
- Stratified folds: the dealing of cards; the share of high wines in every fold.

## Done when

- [ ] 30 tests green (stages 1-4)
