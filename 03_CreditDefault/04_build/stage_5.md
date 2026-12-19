# Stage 5 - The small network, fairness and reasons (2 weeks)

## Before you start

- Read [`05_network.md`](../01_theory/05_network.md) and
  [`06_fairness_and_reasons.md`](../01_theory/06_fairness_and_reasons.md)
- Run [`02_examples/04_network_and_fairness.ipynb`](../02_examples/04_network_and_fairness.ipynb)
- Exercises `ex13`-`ex14`
- Lessons [`20_neurons_softmax`](../../lessons/20_neurons_softmax/LESSON.md),
  [`21_backprop_optimizers`](../../lessons/21_backprop_optimizers/LESSON.md),
  [`17_feature_weights`](../../lessons/17_feature_weights/LESSON.md)

## What you write

| File | Functions |
|---|---|
| `ml/models.py` | `SmallMLP.forward`, `backward` |
| `ml/fairness.py` | `by_group` |
| `ml/explainer.py` | `Explainer.reasons` |

Step by step: [`06_solve/stage_5.md`](../06_solve/stage_5.md)

## Check

```bash
python -m pytest -v tests/test_network_fairness.py
python evaluate.py           # the grids, trend features, the threshold, the test customers (~3 min)
python check_fairness.py     # with and without sex, age, marriage (~40 s)
python check_balance.py      # class weights or only the threshold (~1 min)
```

`test_network_learns_what_a_line_cannot` is XOR: the logistic model must stay below 0.65 AUC
and the network must pass 0.9. If your network does not learn it, check the `(h > 0)` in backward.

## For your book

- The network: the shapes, forward, backward, He start, mini-batches, and the gradient check.
- The comparison: both models on validation and test, the targets (0.74 / 0.76), scikit-learn,
  and which model is the main one and why (the 0.01 rule).
- Class weights against the threshold: the table and the decision.
- Fairness: the tables by sex, age and marriage, with and without them, and the decision.
- The reasons: weight × value, the words, and the limit (reasons from the logistic model, risk
  from the network).

## Done when

- [ ] 29 tests green
- [ ] `reports/results.md`, `fairness.md` and `balance.md` exist and you can defend every decision
