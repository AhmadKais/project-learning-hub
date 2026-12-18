# 04 · Logistic regression from scratch

## Words you need

| Word | Meaning |
|---|---|
| weight w | one number per feature: + raises the risk, - lowers it |
| bias b | the risk when every scaled feature is 0 (an average URL) |
| sigmoid | 1 / (1 + e^-z): any number -> 0..1 |
| log-loss | -[y log p + (1-y) log(1-p)]: being sure and wrong costs a lot |
| gradient | the direction in which the loss grows - we step the other way |
| L2 (reg) | a penalty reg/2 × sum(w²) - prefers small weights |

## Forward, loss, backward, update

    forward:  p = sigmoid(w · x + b)
    loss:     -[y log p + (1-y) log(1-p)] + reg/2 * sum(w²)
    backward: err = p - y
              dL/dw = err * x + reg * w        (mean over the batch)
              dL/db = err
    update:   w = w - lr * dL/dw,   b = b - lr * dL/db

The key result: **error times input**. If the model said 0.9 and the answer was 1, err = -0.1
and the weights move a little; if it said 0.9 and the answer was 0, err = 0.9 and they move a lot.

## One step by hand

Scaled features x = [1.2, 0.0, 2.0], w = [0.4, 1.1, -0.3], b = -0.2, the URL is phishing
(y = 1), lr = 0.1.

| Step | Calculation | Result |
|---|---|---|
| z | 0.4×1.2 + 1.1×0 - 0.3×2.0 - 0.2 | -0.32 |
| p | sigmoid(-0.32) | 0.4207 |
| loss | -log(0.4207) | 0.8659 |
| err | 0.4207 - 1 | -0.5793 |
| new w | w - 0.1 × (-0.5793) × x | [0.4695, 1.1, -0.1841] |
| new b | -0.2 - 0.1 × (-0.5793) | -0.1421 |
| new p | sigmoid(...) | **0.5133** - closer to 1 |

## Why log-loss and not squared error?

Log-loss is **convex** in w for logistic regression: one valley, no local traps, so gradient
descent always finds the best weights. That is not true for neural networks.

## Two checks that the code is right

1. **Gradient check**: change one weight by ±eps, measure the loss, compare
   (loss+ - loss-) / 2eps with dw. Relative gap < 1e-5 (`test_gradient_check`).
2. **Against scikit-learn**: same data, accuracy at 0.5: ours 0.780, sklearn 0.777, gap
   0.003 < 0.01 (`evaluate.py`, `test_same_accuracy_as_sklearn`).

## Our weights (the final model, on scaled features)

| feature | weight | | feature | weight |
|---|---|---|---|---|
| has_suspicious_word | +0.98 | | num_hyphens | **-0.77** |
| num_digits_ratio | +0.84 | | num_subdomains | -0.56 |
| host_length | +0.68 | | uses_https | -0.12 |
| longest_token_length | +0.62 | | vowel_ratio | +0.04 |

Read them like a story: lure words and digits are the strongest signs. The negative weight
of num_hyphens is a property of this dataset, not of phishing in general.

## Common mistakes

- Forgetting to divide by n - the steps grow with the batch size.
- Starting with random weights and no seed - every run is different.
- Saving `model.w` in the checkpoint without `.copy()`.
