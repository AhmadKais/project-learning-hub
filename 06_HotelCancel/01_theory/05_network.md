# 05 · A small neural network

## Words you need

| Word | Meaning |
|---|---|
| neuron | a small logistic-like unit: weighted sum, then an activation |
| hidden layer | neurons between the inputs and the output |
| ReLU | max(0, a): lets positive numbers through, stops negative ones |
| backpropagation | the chain rule, used to send the error from the output back to every weight |
| overfitting | the model memorises the training bookings and gets worse on new ones |

## Why

Logistic regression adds the features up one by one. It cannot learn "long lead time is
risky **unless** it is a company booking". A hidden layer can learn such combinations.

## The shape

```mermaid
flowchart LR
    X[98 inputs] --> H[32 hidden neurons<br/>ReLU]
    H --> P[1 output<br/>sigmoid = risk]
```

    h = ReLU(X @ W1 + b1)        ReLU(a) = max(0, a)
    p = sigmoid(h @ w2 + b2)

W1 is 98 x 32, w2 has 32 numbers: 3,201 weights together.

## Backward - the chain rule, step by step

    e  = (p - y) / N                  same start as logistic
    dw2 = h.T @ e                     output layer, like logistic with h as input
    db2 = sum(e)
    dh  = outer(e, w2) * (h > 0)      send the error back; ReLU lets it pass only where h > 0
    dW1 = X.T @ dh
    db1 = sum of dh over the rows

### A tiny example by hand

x = [1, 2], W1 = [[0.5, -1], [0.25, 0.5]], b1 = 0, w2 = [1, -1], b2 = 0, answer y = 0.

| Step | Calculation | Result |
|---|---|---|
| a = x @ W1 | [1*0.5 + 2*0.25, 1*(-1) + 2*0.5] | [1.0, 0.0] |
| h = ReLU(a) | | [1.0, 0.0] |
| z | 1.0*1 + 0.0*(-1) | 1.0 |
| p | sigmoid(1.0) | 0.7311 |
| e = p - y | | 0.7311 |
| dw2 = h * e | | [0.7311, 0] |
| dh = e * w2 * (a > 0) | [0.7311*1*1, 0.7311*(-1)*0] | [0.7311, 0] |

The second neuron was "off" (a = 0), so it gets no blame and does not change.

## Starting weights

All zeros would make all 32 neurons the same forever. We start W1 with random numbers of size
`sqrt(2 / inputs)` (He init, good for ReLU) and a fixed seed, so every run is the same.

## Early stopping

The training loss always goes down. The validation loss goes down, then up - the network
starts to memorise. `EarlyStopping` watches validation AUC, keeps a copy of the best weights,
and stops after 8 epochs with no new best. In the real run the network stopped at epoch 36 and
went back to the best epoch, 28.

## Was the network worth it?

| Model | Test AUC | Accuracy |
|---|---|---|
| logistic regression | 0.862 | 76.3% |
| network, 32 hidden | 0.872 | 77.9% |

A small gain. Your proposal says: if it is similar, the logistic model is easier to explain.
Both are fine results - report them honestly.

## In real life

Networks with one small hidden layer are common for tables (bookings, customers, sensors).
Big networks win on pictures and text; on tables a small network or a simple model is
often just as good - exactly what we saw here.

## Common mistakes

- Forgetting to keep `h` from forward - backward needs it.
- `(h > 0)` written as `(X > 0)` - the ReLU mask belongs to the hidden layer.
- Keeping the LAST weights instead of the BEST ones after early stopping.

Lessons: [`20_neurons_softmax`](../../lessons/20_neurons_softmax/LESSON.md) ·
[`21_backprop_optimizers`](../../lessons/21_backprop_optimizers/LESSON.md) ·
[`24_training_in_practice`](../../lessons/24_training_in_practice/LESSON.md)
