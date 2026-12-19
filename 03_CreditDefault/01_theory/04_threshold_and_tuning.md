# 04 · The threshold, callbacks and tuning

## From a risk to a decision

The model gives a risk. The agent needs a yes or no: **call or not?** We choose a threshold `t`:
call everyone with `p ≥ t`. Then four kinds of customers:

| | we call | we don't call |
|---|---|---|
| **did not pay** | TP - saved | FN - **missed** |
| **paid** | FP - a call for nothing | TN |

```
precision = TP / (TP + FP)    of the customers we called, how many were really in danger
recall    = TP / (TP + FN)    of the customers in danger, how many did we call
```

## Why not 0.5?

Only 22% do not pay, so the model rarely says more than 0.5. At 0.5 the network calls 552 of the
4,500 test customers and finds only **37%** of the defaulters. A lower threshold finds more, but
calls more payers too. Who decides? **Money.**

## The threshold by cost

A call costs 10. A debt we did not try to save costs 50 (the numbers live in `config.py`).

```
cost(t) = (TP + FP) · 10 + FN · 50
```

By hand - five customers, risks 0.9, 0.6, 0.45, 0.35, 0.05, answers 1, 1, 0, 1, 0:

| t | we call | missed | cost |
|---|---|---|---|
| 0.1 | 4 | 0 | 40 |
| 0.3 | 4 | 0 | 40 |
| 0.4 | 3 | 1 | 30 + 50 = 80 |
| 0.5 | 2 | 1 | 20 + 50 = 70 |

0.1 and 0.3 cost the same; we take the **higher** one (fewer calls for the same money). This is
`test_threshold`, exactly as in the proposal.

`ThresholdPicker` tries every t from 0.01 to 0.99 **on the validation customers** and takes the
cheapest. On our data: **t = 0.33**, cost 32,120. Calling everyone costs 45,000, calling nobody
51,400.

| call | missed debt | threshold | customers called |
|---|---|---|---|
| 10 | 20 | 0.51 | 12% |
| 10 | 50 | **0.33** | 24% |
| 10 | 100 | 0.10 | 71% |
| 10 | 1000 | 0.03 | 99% |

When a missed debt is very expensive, call almost everyone - the proposal's example (10 against
1,000) gives 0.03. **The threshold is part of the model**: it goes into the bundle, and the server
decides with it, never with 0.5.

## The ROC curve

For every threshold: the share of payers we call (x) against the share of defaulters we find (y).
The diagonal is a coin. AUC is the area under the curve. The station draws both models' curves
and the cost curve with the chosen threshold.

## Callbacks (the Observer pattern)

After every epoch `train` gives the logs - train/validation loss and AUC - to a list of callbacks.
Each one does its own job, and `train` does not know them:

| Callback | Job |
|---|---|
| `HistoryLogger` | keeps every epoch; the station saves them to the `epochs` table |
| `EarlyStopping` | stops when the validation loss has not improved for `patience` epochs, and puts back the best weights |
| `LiveChart` | sends the epoch to the window (through a queue - the window draws it) |

Early stopping watches the **validation loss**, not the AUC: AUC jumps up and down in the first
epochs and stopped our logistic model at epoch 4.

## Tuning

Every setting is chosen on validation, never on test:

| Model | Grid | Chosen | Validation AUC |
|---|---|---|---|
| logistic | lr {0.5, 1, 2} × λ {0, 0.001, 0.01} | lr 1.0, λ 0 | 0.7685 |
| network | hidden {8, 16, 32} × lr {0.01, 0.05} | 8, lr 0.05 | 0.7872 |
| both | the threshold | 0.33 (network) | - |

16 hidden neurons got 0.7871 - the same. We take the smaller one.

## Words

| Word | Meaning |
|---|---|
| threshold | the risk from which we call |
| FP / FN | a call for nothing / a missed defaulter |
| ROC | recall against the payers called, for every threshold |
| patience | how many epochs without improvement before stopping |

## Check yourself

1. In the hand example, what is the cost at t = 0.95?
2. The call becomes cheaper (5 instead of 10). Will the threshold go up or down?
3. Why must the threshold be chosen on validation and not on test?
