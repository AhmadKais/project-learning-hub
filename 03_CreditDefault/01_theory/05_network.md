# 05 · The small network and class weights

## Why a network?

Logistic regression draws one straight line (a flat surface) between "pays" and "does not pay".
It can add "late" and "bill near the limit", but it cannot say "**late AND** near the limit is
much worse than each alone". A hidden layer can.

```
26 features ──► 8 neurons: h = ReLU(X·W1 + b1) ──► p = σ(h·w2 + b2)
                 W1: 26 × 8, b1: 8                   w2: 8, b2: 1        → 225 numbers to learn
```

ReLU(z) = max(0, z): a neuron is "off" (0) or passes its value. Each neuron learns one pattern,
and the last layer is a logistic regression on the patterns.

## Forward and backward

Forward is the two lines above. Backward goes the other way, with the chain rule. `e = (p − y)/n`
as before:

```
dw2 = hᵀ · e                    db2 = Σ e
dh  = outer(e, w2) · (h > 0)    ← the error goes back through w2, and only through neurons that were on
dW1 = Xᵀ · dh                   db1 = column sums of dh
```

(plus λ·W1 and λ·w2 for L2). `test_gradients_network` checks all four against the numeric
derivative: gap < 1e-5. One trick: put b1 a little above 0 in the test, so no neuron sits exactly
on the corner of ReLU, where the derivative does not exist.

## The start matters

If all the weights start at 0, all 8 neurons get the same gradient and stay the same forever. So
W1 starts random, with the **He** size `√(2 / 26)` - right for ReLU: not so big that the neurons
explode, not so small that they all die. The seed is fixed (42), so two runs give the same network.

## Mini-batches

The logistic model takes one step on all 21,000 customers per epoch. The network takes many small
steps: the customers are shuffled and cut into batches of 64 → 329 steps per epoch. It learns in
fewer epochs (best epoch 42, 5 seconds) and the small noise helps it out of flat places.

## The proof that it sees combinations

`test_network_learns_what_a_line_cannot` makes XOR data: "default when exactly one of two signs is
on". No line can split it. Logistic AUC stays near 0.5; the network gets above 0.9.

## On our customers

| | validation AUC | test AUC |
|---|---|---|
| logistic | 0.7685 | 0.7531 |
| network (8 neurons) | **0.7872** | **0.7758** |

The proposal said: "if the network does not clearly improve the AUC, the logistic model is the
main one". We set "clearly" to 0.01 before looking (`CLEARLY_BETTER`). The gap is 0.019, so the
network is the main model and decides the risk. The **reasons** still come from the logistic model
(chapter 06): a network's 225 numbers do not turn into three sentences.

The top 10% lists of the two models share 73% of their customers - mostly the same people, the
network moves some up and down.

## Class weights or only the threshold?

An open question of the proposal. Only 22% do not pay, so we could make each defaulter count more
in the loss - `pos_weight` = payers / defaulters = 3.58:

```
L = −[ 3.58 · y · ln p + (1 − y) · ln(1 − p) ]      →   e = (p − y) · (1 + 2.58·y) / n
```

(`check_balance.py`, each with its cheapest threshold on validation):

| model | defaulter weight | val AUC | threshold | val cost | mean risk |
|---|---|---|---|---|---|
| logistic | 1 | 0.7685 | 0.22 | 32,430 | 0.22 |
| logistic | 3.58 | 0.7711 | 0.49 | 32,210 | 0.44 |
| network | 1 | 0.7872 | 0.33 | 32,120 | 0.23 |
| network | 3.58 | 0.7899 | 0.49 | 31,740 | 0.44 |

The gain is small (0.003 AUC, 1% of the cost) - and the price is high: the mean risk doubles,
so the agent would see "risk 53%" for a customer whose real chance is lower. **We train without
class weights and let the threshold do the balancing.**

One trap we fell into: the weights make the gradient about 1.6 times bigger. With the same
learning rate the weighted logistic jumped around and stopped at epoch 2 (AUC 0.74) - it looked
like "weights are bad". Dividing the learning rate by the mean weight fixed it. Compare two ideas
only after each one gets a fair chance.

## Check yourself

1. How many numbers would a network with 16 hidden neurons learn?
2. Why can't all the weights start at 0?
3. What does `(h > 0)` do in the backward line?
