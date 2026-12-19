# Stage 6b - Softmax, the network, and the nested comparison (2 weeks)

## Before you start

- Read [`07_softmax_and_network.md`](../01_theory/07_softmax_and_network.md) - softmax and the backward pass by hand
- Run [`02_examples/04_softmax_and_network.ipynb`](../02_examples/04_softmax_and_network.ipynb)
- Exercises `ex13`, `ex14`
- Lessons [`20_neurons_softmax`](../../lessons/20_neurons_softmax/LESSON.md) · [`21_backprop_optimizers`](../../lessons/21_backprop_optimizers/LESSON.md) · [`24_training_in_practice`](../../lessons/24_training_in_practice/LESSON.md)

## What you write

| File | Functions |
|---|---|
| `ml/netfit.py` | `softmax`, `class_weights`, `weighted_ce`, `output_grad`, `sgd_step` |
| `ml/softmax.py` | `SoftmaxClassifier.backward` |
| `ml/mlp.py` | `NeuralNetClassifier.forward`, `backward` |
| `ml/evaluation.py` | `run_fold` |

## Check

```bash
python -m pytest -v tests/test_nets.py tests/test_evaluation.py
python evaluate.py          # about 3 minutes
```

- `test_gradient_softmax` and `test_gradient_network` - the numerical gradient check of the
  proposal, gap under 1e-6.
- `test_outer_test_fold_is_never_seen` - spies on the tuning and the weights: no test row may
  reach them.

## For your book

- The forward pass, the weighted loss, the backward pass layer by layer, the update with
  momentum. The gradient check table.
- He start, dropout, early stopping - and the curves from the notebook: without early stopping
  the validation loss goes up while the training loss goes down.
- The nested table: 7 models on the same 5 folds, mean ± std (`reports/evaluation.md`).
- Not nested (0.590) against nested (0.582) - why the second is the honest one.
- The lazy against the eager learner: both near 0.57-0.58. What does it say about the labels?

## Done when

- [ ] 51 tests green (stages 1-6b)
- [ ] `reports/evaluation.md` written
