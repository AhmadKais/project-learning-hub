# 05 · Logistic regression, callbacks and the gradient check

## Words you need

| Word | Meaning |
|---|---|
| weight w | one number per feature: + pushes to spam, - to ham |
| sigmoid | 1 / (1 + e^-z) - turns any number into 0..1 |
| cross-entropy | the loss: -[y log p + (1-y) log(1-p)] |
| mini-batch | 64 messages at a time, one step after each batch |
| epoch | one pass over all the training messages |
| L2 (lam) | a penalty lam × sum(w²) so no weight grows too big |
| callback | an object the training calls after every epoch (Observer pattern) |

## Forward, loss, backward, step

    forward:   p = sigmoid(X @ w + b)
    loss:      mean of -[y log p + (1-y) log(1-p)]  +  lam * sum(w²)
    backward:  g = (p - y) / n
               dw = X.T @ g + 2 * lam * w
               db = sum(g)
    step:      w = w - lr * dw,   b = b - lr * db

## One step by hand

3 features x = [0.6, 0.8, 0.0], w = [0.5, -0.3, 0.2], b = -0.4, the message is spam (y = 1),
lr = 0.5, no L2.

| Step | Calculation | Result |
|---|---|---|
| z | 0.5×0.6 - 0.3×0.8 + 0.2×0 - 0.4 | -0.34 |
| p | sigmoid(-0.34) | 0.4158 |
| loss | -log(0.4158) | 0.8775 |
| p - y | 0.4158 - 1 | -0.5842 |
| dw | -0.5842 × [0.6, 0.8, 0.0] | [-0.3505, -0.4674, 0] |
| new w | w - 0.5 × dw | [0.6753, -0.0663, 0.2] |
| new b | -0.4 - 0.5 × (-0.5842) | -0.1079 |
| new p | sigmoid(...) | **0.5607** - closer to 1 |

The third weight did not move: its feature was 0. In a sparse text vector most weights do
not move in a step - only the words of the batch.

## The gradient check

How do you know your `backward` is right? Change one weight by a tiny eps and see how much
the loss moves:

    numeric gradient = (loss(w + eps) - loss(w - eps)) / (2 * eps)

It must equal `dw` from backward. `test_gradient_check` asks for a gap < 1e-6.

## Callbacks (Observer)

`fit()` does not know about charts, files or databases. After every epoch it calls
`on_epoch_end(model, epoch, logs)` of every callback:

| Callback | What it does |
|---|---|
| LossLogger | keeps the history for the chart |
| Checkpoint | keeps a copy of w, b from the epoch with the lowest val_loss, puts it back at the end |
| EarlyStopping | 5 epochs without a better val_loss -> `model.stop = True` |
| FunctionCallback | sends the epoch to the screen (the live chart in the Retrain tab) |

Our run: the val_loss stopped improving around epoch 60; training stopped at 64-87.

## Choosing lr and lam

| lr \ lam | 1e-5 | 1e-4 | 1e-3 |
|---|---|---|---|
| 0.1 | 0.780 | 0.768 | 0.566 |
| 0.5 | 0.925 | 0.911 | 0.624 |
| **2.0** | **0.931** | 0.913 | 0.637 |

(CV F1.) With L2-normalised TF-IDF the numbers are small, so the steps need a big lr.
lam = 1e-3 pulls the weights to 0 too hard.

## Common mistakes

- Forgetting the `/ n` in g - the steps become 64 times bigger.
- Shuffling X but not y (shuffle the row numbers and use them for both).
- Checkpoint saving `model.w` and not `model.w.copy()` - it keeps pointing at the changing weights.
