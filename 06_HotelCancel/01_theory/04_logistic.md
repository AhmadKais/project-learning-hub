# 04 · Logistic regression by hand

## Words you need

| Word | Meaning |
|---|---|
| weight | how much one feature pushes the risk up (+) or down (-) |
| sigmoid | the S-shaped function that turns any number into 0..1 |
| loss | one number that says how wrong the model is - we make it smaller |
| gradient | the direction in which the loss grows; we step the other way |
| learning rate (lr) | the size of each step |
| epoch | one pass over all the training bookings |

## The idea

Give every feature a weight. Add them up. Squash the sum into 0..1.

    z = w1*x1 + w2*x2 + ... + b
    p = sigmoid(z) = 1 / (1 + e^(-z))

A positive weight pushes toward "will cancel", a negative one toward "will come".

| z | -4 | -2 | 0 | 2 | 4 |
|---|---|---|---|---|---|
| sigmoid(z) | 0.018 | 0.119 | 0.5 | 0.881 | 0.982 |

## The loss: cross-entropy

For one booking with answer y (1 = cancelled) and risk p:

    loss = -[ y*log(p) + (1-y)*log(1-p) ]

If y = 1 and p = 0.99 the loss is 0.01. If y = 1 and p = 0.01 the loss is 4.6. Being sure and
wrong costs a lot. We also add `lam/2 * sum(w^2)` (L2) so no weight grows too big.

## The gradient (the magic is simple)

For logistic regression the derivative comes out very short:

    e = (p - y) / N
    gradient of w = X.T @ e + lam * w
    gradient of b = sum(e)

Then one step downhill: `w = w - lr * gradient`.

## One step by hand

Two features: `lead_time` (scaled) x1 = 1.5, `special requests` (scaled) x2 = 1.0.
Weights w = [0.8, -0.5], b = -0.2. The guest **cancelled** (y = 1). Learning rate 0.1.

| Step | Calculation | Result |
|---|---|---|
| z | 0.8*1.5 + (-0.5)*1.0 + (-0.2) | 0.5 |
| p | 1 / (1 + e^-0.5) | 0.6225 |
| loss | -log(0.6225) | 0.4741 |
| p - y | 0.6225 - 1 | -0.3775 |
| gradient w | -0.3775 * [1.5, 1.0] | [-0.5663, -0.3775] |
| new w | [0.8, -0.5] - 0.1 * gradient | [0.8566, -0.4622] |
| new b | -0.2 - 0.1 * (-0.3775) | -0.1622 |
| new p | sigmoid(0.8566*1.5 - 0.4622 - 0.1622) | 0.6594 |
| new loss | -log(0.6594) | 0.4165 |

The risk went up from 0.62 to 0.66 and the loss went down. That is learning.

## Mini-batches

78,703 bookings are too many for one step. We shuffle them and take 128 at a time: one step per
batch, about 615 steps per epoch.

## How do I know my gradient is right? The gradient check

Move one weight a tiny bit (eps = 1e-6) up and down and measure the loss:

    numeric gradient = (loss(w + eps) - loss(w - eps)) / (2 * eps)

It must be almost equal to your formula: relative gap below 1e-5. This is
`tests/test_logistic.py::test_gradients_match`, and it is a goal in your proposal.

## In real life

Logistic regression is still used every day for credit scores, medical risk scores and spam
filters, because a doctor or a bank can read the weights and explain the decision.

## Common mistakes

- Forgetting to divide by N - the step size then depends on the batch size.
- A learning rate too big: the loss jumps up and down or becomes `nan`.
- Not clipping `p` before `log(p)` - `log(0)` is minus infinity.

## Check yourself

1. Weight of `deposit_type=Non Refund` is large and positive. Does a non-refundable deposit
   make guests cancel? (no - 99.4% of those bookings were cancelled, but 63% are group bookings;
   correlation is not cause)
2. What does lam do if it is huge? (all weights shrink to 0, every risk becomes the same)

Lesson: [`lessons/12_logistic_regression`](../../lessons/12_logistic_regression/LESSON.md)
