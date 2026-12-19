# 03 · Logistic regression and AUC

## The model

Every customer is 26 numbers `x`. The model has one weight per number, `w`, and a bias `b`:

```
z = x · w + b               (any number)
p = σ(z) = 1 / (1 + e^−z)    (between 0 and 1: the risk)
```

| z | σ(z) |
|---|---|
| −3 | 0.047 |
| 0 | 0.5 |
| 1 | 0.731 |
| 3 | 0.953 |

A positive weight means "more of this feature, more risk" (the features are scaled, so the weights
can be compared). After training:

| Feature | Weight | In words |
|---|---|---|
| months_late | +0.699 | late in many of the 6 months - the strongest sign |
| delay_trend | +0.166 | the delay grows |
| LIMIT_BAL | −0.155 | a big limit - the bank trusts him |
| PAY_AMT3 | −0.118 | he paid a lot 2 months ago |
| PAY_0 | +0.115 | late now |
| PAY_4 | −0.096 | ?! |

Why is PAY_4 negative - is being late 4 months ago good? No. months_late already counts that
month; PAY_4 only corrects it a little. When features overlap, one weight alone does not tell the
story. This is why the reasons ([chapter 06](06_fairness_and_reasons.md)) use weight × the
customer's own value, and only the ones that push the risk **up**.

## The loss: cross-entropy

For one customer with answer `y` (1 = did not pay):

```
L = −[ y · ln p + (1 − y) · ln(1 − p) ]
```

He did not pay and we said p = 0.9 → L = 0.105. We said p = 0.1 → L = 2.303. Being sure and wrong
costs a lot. We take the mean over all the training customers, and add `λ/2 · Σ w²` (L2) so the
weights do not grow without need.

## The gradient - one short line

The derivative of L by z is simply **p − y**. So, with `e = (p − y) / n` for every customer:

```
dL/dw = Xᵀ · e + λ·w
dL/db = Σ e
```

And one step of gradient descent: `w ← w − lr · dL/dw`, `b ← b − lr · dL/db`.

## By hand: one customer, one step

x = [1, 2], w = [0.5, −0.25], b = 0, y = 1, lr = 0.1, λ = 0.

1. z = 0.5·1 − 0.25·2 + 0 = 0 → p = 0.5 → L = −ln 0.5 = 0.693
2. e = p − y = −0.5
3. dw = x · e = [−0.5, −1.0], db = −0.5
4. w = [0.5 + 0.05, −0.25 + 0.1] = [0.55, −0.15], b = 0.05
5. again: z = 0.55 − 0.3 + 0.05 = 0.3 → p = 0.574 → L = 0.554. The loss went down.

## The gradient check

How do you know that `backward` is right? Move one weight a tiny bit and look at the loss:

```
numeric = (L(w + ε) − L(w − ε)) / 2ε          ε = 1e-6
relative gap = |numeric − analytic| / (|numeric| + |analytic|)
```

The proposal asks for a gap below **1e-5**. `test_gradients_logistic` checks it - with and without
class weights. A forgotten `/ n`, a wrong sign or a missing `λ·w` gives a gap of 0.1 or more.

## AUC

Take one customer who did not pay and one who paid. **AUC is the chance that the model gave the
first one the higher risk.** 0.5 = a coin, 1.0 = every defaulter above every payer. AUC does not
need a threshold - that is why we compare models with it before choosing one.

By hand - four customers:

| customer | y | p |
|---|---|---|
| A | 0 | 0.1 |
| B | 0 | 0.4 |
| C | 1 | 0.35 |
| D | 1 | 0.8 |

The pairs (defaulter, payer): (C, A) ✓, (C, B) ✗, (D, A) ✓, (D, B) ✓ → 3 of 4 → **AUC = 0.75**.
Equal risks count half.

With 30,000 customers we do not check 50 million pairs. Sort by p and give ranks 1..n (equal p
values share their average rank). Then:

```
AUC = (sum of the defaulters' ranks − n1·(n1 + 1)/2) / (n1 · n0)
```

In the example the ranks are A1, C2, B3, D4 → (2 + 4 − 3) / (2 · 2) = 0.75. The same number.

## Our results

| | lr | λ | best epoch | validation AUC |
|---|---|---|---|---|
| chosen | 1.0 | 0 | 195 | 0.7685 |
| too big a step | 2.0 | 0 | 10 | 0.7269 |

Test AUC **0.7531** (target ≥ 0.74). scikit-learn's LogisticRegression on the same 26 features:
0.7529 - a gap of 0.0002 (`test_sklearn_match` asks for < 0.01). So our gradient descent is right.

λ did not help (0.001 and 0.01 were a little worse): 21,000 customers and 26 weights - there is
nothing to overfit.

## Mistakes we saw

- `np.exp(-z)` with z = −1000 → overflow. We clip z to −30..30.
- `ln(0)` when p is exactly 0 or 1 → clip p to 1e-12..1−1e-12.
- AUC on accuracy's labels (0/1) instead of the probabilities - AUC needs the order of the risks.

## Check yourself

1. Do the next step of the hand example. What is p after it?
2. Why is AUC better than accuracy for comparing two models here?
3. Your gradient check gives 0.5. Name two bugs that could cause it.
