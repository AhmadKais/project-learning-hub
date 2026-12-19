# 04 · Softmax regression from scratch

## Words you need

| Word | Meaning |
|---|---|
| score z | one number per person: z = x W + b |
| softmax | exp(z) / sum(exp(z)): scores -> probabilities that add up to 1 |
| cross-entropy | -log(the probability given to the right person) |
| one-hot | a vector of zeros with a 1 at the right person |
| L2 (lam) | a penalty lam/2 · sum(W²) for big weights |

Softmax is logistic regression for more than two classes - and the last layer of almost every
neural network that classifies.

## Forward, loss, backward, update (the proposal's pseudo-code)

    forward:   z = Z @ W + b;   z -= max(z)          # so exp never overflows
               p = exp(z) / sum(exp(z))
    loss:      -mean(log p[right person]) + lam/2 * sum(W²)
    backward:  g = p;  g[the right person] -= 1;  g /= N
               dW = Z.T @ g + lam * W;   db = sum of g
    update:    W -= lr * dW;   b -= lr * db

W is 50 x 40: one column of 50 weights per person.

## By hand: three people

Scores z = (2.6, 1.1, 0.3) for person_07, person_12, person_31; the photo is person_07.

| | person_07 | person_12 | person_31 |
|---|---|---|---|
| exp(z - 2.6) | 1 | 0.223 | 0.100 |
| p = divide by 1.323 | **0.756** | 0.169 | 0.076 |
| one-hot | 1 | 0 | 0 |
| p - one-hot | -0.244 | 0.169 | 0.076 |

loss = -log(0.756) = **0.280**. The gradient pushes person_07's score up and the others down,
each by how wrong it was. "p minus the truth" - the same in every deep network.

## Why subtract max(z)?

exp(1000) is infinity. exp(1000 - 1001) is fine, and the probabilities do not change
(`test_softmax_rows_sum_to_one_even_for_big_scores`).

## Two checks

1. **Gradient check**: change one weight by ±1e-6 and compare (loss+ - loss-) / 2e-6 with dW.
   The gap is under 1e-6 (`test_gradient_check`).
2. **Against scikit-learn**: LogisticRegression on the same 50 coefficients - test accuracy
   0.938, the same as ours.

## Baselines (the same 80 test photos)

| Model | Accuracy |
|---|---|
| random guess | 0.025 (1 in 40) |
| 1-NN on raw pixels | 0.925 |
| 1-NN on the 50 PCA numbers | 0.925 (0.895 ± 0.030 over 5 splits) |
| **softmax on the 50 PCA numbers (ours)** | **0.938** (0.932 ± 0.006) |

Softmax is a little better and much steadier - and it gives a probability, which the reject
rule needs. 1-NN gives only "the closest photo".

## Common mistakes

- Forgetting `/= N` - the step grows with the batch size.
- Using integer labels without one-hot in the gradient (the `-= 1` at the right place).
- Comparing loss values with different lam: the L2 part is inside the loss.
