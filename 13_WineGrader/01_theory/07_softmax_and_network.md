# 7 · Softmax regression and a small network

The eager family: squeeze the 4,000 wines into a few hundred numbers.

## Softmax regression

One score per grade: z = x · W + b (W is 12 × 3). Softmax turns scores into probabilities:

    p_c = exp(z_c − max z) / Σ exp(z_j − max z)

Subtracting the biggest score changes nothing in the result, but exp(1000) would overflow.

📄 **By hand**: z = (2.6, 1.1, 0.3) → exp(0, −1.5, −2.3) = (1, 0.223, 0.100), sum 1.323 →
**(0.756, 0.169, 0.076)**.

## The weighted loss

Cross-entropy: −log(the probability of the right grade). Every grade gets a weight:

    cw_c = n / (3 · count_c)        loss = mean of cw[y] · −log p[y]

High wines are 19%, so cw_high = 1 / (3 · 0.19) = 1.75; medium 0.76. A mistake on a high wine
costs 2.3 times more - the eager version of alpha.

## The gradient (softmax + cross-entropy)

    dLoss / dz = cw[y] · (P − Y) / n          (Y = 1 at the right grade)
    dW = Xᵀ · G      db = Σ G

## The network: 12 → H → 3

```
A1 = X W1 + b1          H neurons
H  = max(A1, 0)         ReLU
P  = softmax(H W2 + b2)
```

ReLU lets it learn bends - for example "high acidity hurts only when alcohol is low".

**Backward**, layer by layer with the chain rule:

```
d2  = cw[y] (P − Y) / n
dW2 = Hᵀ d2        db2 = Σ d2
dH  = d2 W2ᵀ
dA1 = dH · (A1 > 0)       the ReLU lets the gradient through only where it was positive
dW1 = Xᵀ dA1       db1 = Σ dA1
```

**Checking it**: change one weight by ±1e-6, (loss⁺ − loss⁻) / 2e-6 must equal the computed
gradient. The tests demand a gap under 1e-6 for softmax and for the network.

## Training details

| | why |
|---|---|
| He start: W ~ N(0, √(2 / inputs)) | the signal keeps its size through ReLU |
| SGD with momentum 0.9, batches of 64 | v = 0.9 v − lr · g; p += v - rolls through small bumps |
| dropout (0 or 0.2) | in training, switch off random neurons; the network cannot lean on one |
| early stopping on the validation loss, patience 10, keep the best | stops before it learns the training wines by heart |

The network grid (H 16/32/64, lr 0.01/0.05/0.1, dropout 0/0.2) is chosen on a validation part
of each outer training fold - the test fold stays closed.

## The result

| | macro-F1 | recall high | predicting one wine |
|---|---|---|---|
| softmax | 0.538 | 0.68 | microseconds |
| network | 0.570 | 0.70 | microseconds |
| k-NN | 0.582 | 0.58 | 0.7 ms |

The network almost reaches k-NN and finds more high wines (its class weights push harder than
alpha 0.5). Softmax is a straight line between grades - not enough here. Both families stop
near 0.57-0.58: the limit is in the noisy labels, not in the algorithm. k-NN is chosen for the
server because it **explains** its answer with real wines.
