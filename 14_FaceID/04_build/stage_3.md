# Stage 3 - Softmax, the gradient and the callbacks (2 weeks)

## Before you start

- Read [`04_softmax.md`](../01_theory/04_softmax.md) and [`05_training_callbacks_tuning.md`](../01_theory/05_training_callbacks_tuning.md)
- Run the first half of [`02_examples/03_softmax_training.ipynb`](../02_examples/03_softmax_training.ipynb)
- Exercises `ex10` - `ex12`
- Lessons [`20_neurons_softmax`](../../lessons/20_neurons_softmax/LESSON.md) ·
  [`21_backprop_optimizers`](../../lessons/21_backprop_optimizers/LESSON.md) ·
  [`24_training_in_practice`](../../lessons/24_training_in_practice/LESSON.md)

## What you write

| File | Functions |
|---|---|
| `ml/softmax.py` | `softmax`, `forward`, `cross_entropy`, `loss`, `backward`, `step`, `train_epoch` |
| `ml/nearest.py` | `NearestNeighbour.predict_proba` (the baseline) |
| `ml/callbacks.py` | `EarlyStopping.on_epoch_end`, `on_train_end` |
| `ml/trainer.py` | `Trainer.fit` |

Step by step: [`06_solve/stage_3.md`](../06_solve/stage_3.md)

## Check

```bash
python -m pytest -v tests/test_softmax.py tests/test_callbacks.py
```

## For your book

- Forward, loss, backward, update - with the 3-person example by hand.
- Why "p minus one-hot" and why subtract max(z).
- The gradient check (the proposal's target: a gap under 1e-6).
- The Observer pattern: the three callbacks, and the learning curves.

## Done when

- [ ] 24 tests green (stages 1-3)
