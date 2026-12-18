# Stage 4 - The neural network and the callbacks (2 weeks)

## Before you start

- Read [`05_network.md`](../01_theory/05_network.md) - do the tiny example by hand
- Run the first half of [`02_examples/04_network_and_threshold.ipynb`](../02_examples/04_network_and_threshold.ipynb)
- Exercise `ex14`
- Lessons [`20_neurons_softmax`](../../lessons/20_neurons_softmax/LESSON.md) ·
  [`21_backprop_optimizers`](../../lessons/21_backprop_optimizers/LESSON.md) ·
  [`24_training_in_practice`](../../lessons/24_training_in_practice/LESSON.md)

## What you write

| File | Functions |
|---|---|
| `ml/models.py` | `MLP.forward`, `MLP.backward`, `make_model` |
| `ml/callbacks.py` | `EarlyStopping.on_epoch_end`, `restore`, `HistoryLogger.on_epoch_end` |

Step by step: [`06_solve/stage_4.md`](../06_solve/stage_4.md)

## Check

```bash
python -m pytest -v tests/test_mlp.py
```

## Tuning (the proposal's "hyper-parameters" process)

Try and write a table: hidden size 16 / 32 / 64, learning rate 0.01 / 0.02 / 0.05, lam 1e-4 /
1e-3. Use the **validation** AUC to choose - never the test. Use `train.py` or the training
screen after stage 5.

## For your book

- The network drawing (98 -> 32 -> 1) and the backward formulas.
- The callbacks as the Observer pattern: the training loop does not know who is watching.
- The tuning table and the curves (training loss down, validation loss down then up).

## Done when

- [ ] 20 tests green (stages 1-4)
- [ ] you can explain why the second neuron in the tiny example got no update
