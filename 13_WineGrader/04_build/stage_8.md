# Stage 8 - Measure the k-d tree, finish the book (2 weeks)

## What you write

| File | Functions |
|---|---|
| `ml/prune.py` | `compare`, `curve` |

## Check

```bash
python -m pytest -q                      # all 80
python evaluate.py
```

## The measurements of the proposal

| Target | Where |
|---|---|
| macro-F1 (nested) ≥ 0.55 | `reports/evaluation.md`, the model table |
| recall of high ≥ 0.55 | the same table |
| ≥ 10 points of accuracy over "always medium" | the same table |
| ≥ 0.05 macro-F1 over the class centres | the same table |
| scaled clearly better than raw | the knn-unscaled row |
| learned weights against uniform: measured and explained | knn-uniform against knn-weighted; the weights per fold |
| red / white gap: reported and explained | "Red and white" |
| the tree checks < 25% of the wines with 4 features | the pruning table |
| the pruning curve up to 12 features: measured and explained | the pruning table and figure |
| network against k-NN on the same folds | the model table |
| < 20 ms per wine | the ms column; the round trip of the server |
| full nested CV < 10 minutes | the first line of the report |

## The decision the measurement makes

If the tree is slower than the linear search at 12 features (it is, about 12 times),
`SERVER_INDEX` stays `"linear"`. Write this in the book as a result, not as a failure.

## For your book

- Every table of `reports/evaluation.md` with its explanation.
- The limits: noisy labels (the tasters disagree), a white majority, one region of Portugal.
- What you would do next (the proposal's future work): a random forest on the same folds, a
  "what if" screen, k-NN regression of the exact score, a ball tree, NCA metric learning, an
  adaptive k, wines from other regions. SMOTE was considered for the imbalance and left out.
- UML: the class diagram (Classifier, NeighbourIndex, the callbacks), the sequence of a grade
  request and of a deploy.

## Done when

- [ ] 80 tests green
- [ ] the book and the presentation are ready
