# Stage 6 - Tuning, callbacks and learned weights (3 weeks)

## Before you start

- Read [`06_tuning_weights_callbacks.md`](../01_theory/06_tuning_weights_callbacks.md) and the nested part of [`05_honest_evaluation.md`](../01_theory/05_honest_evaluation.md)
- Finish [`02_examples/03_kdtree_tuning_weights.ipynb`](../02_examples/03_kdtree_tuning_weights.ipynb)
- Exercise `ex12`
- Lesson [`17_feature_weights`](../../lessons/17_feature_weights/LESSON.md)

## What you write

| File | Functions |
|---|---|
| `ml/fold_distances.py` | `FoldDistances.changed`, `nearest`, `predict` |
| `ml/callbacks.py` | `Checkpoint.on_end`, `EarlyStopping.on_end` |
| `ml/tuning.py` | `sweep_k`, `choose` |
| `ml/weights.py` | `learn_weights` |

## Check

```bash
python -m pytest -v tests/test_folds_distances.py tests/test_callbacks_weights.py
python train.py
```

- `test_incremental_equals_from_scratch` - the trick of the proposal is exact.
- `test_same_answers_as_the_classifier` - the fast vote over a whole fold gives exactly what
  `KNNClassifier` gives wine by wine.
- `test_noise_loses_weight` - a loud feature that is only noise must lose weight.

`train.py` tunes on all the wines (about 10 s), learns the weights (about 30 s) and writes the
bundle. Expect: z-score, p = 1, alpha = 0.5, k = 17; weights chlorides × 2 and density × 0.

## For your book

- The grid and **the rule written before looking**: within 0.005 of the best F1 → the best recall
  of high wines.
- The k curve and its shape: noise for small k, the rare grade washed out for big k.
- Coordinate search: why no gradient (F1 counts right and wrong), the factors, the 0.002.
- The incremental formula D_new = D + (w_new − w_old)|Δ_i|^p and the time it saves.
- The learned weights against your guess from stage 2. Density × 0: why?
- The callbacks table: what each does, where it is used, and why the loop does not know them.

## Done when

- [ ] 42 tests green (stages 1-6)
- [ ] `train.py` writes `bundles/current/`
