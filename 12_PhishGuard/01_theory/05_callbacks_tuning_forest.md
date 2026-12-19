# 05 · Callbacks, tuning and the random forest

## Words you need

| Word | Meaning |
|---|---|
| callback | an object the training loop calls after every epoch (Observer) |
| early stopping | stop when validation stops improving |
| k-fold CV | k parts, each is the test once, report mean ± std |
| grouped folds | a domain is in one fold only |
| decision tree | questions like "has_ip_host > 0.5?" until a leaf says phishing or not |
| Gini | impurity of a node: 1 - sum of p_c² (0 = pure) |
| random forest | many trees on random samples and random features, averaged |

## The three callbacks of the proposal

| Callback | Rule | Why |
|---|---|---|
| Checkpoint | keep w, b when validation F1 is the best so far; put them back at the end | the result is the best epoch, not the last |
| EarlyStopping | 10 epochs without a better F1 -> stop | saves time, stops over-fitting |
| ReduceLR | 5 epochs without a better F1 -> lr × 0.5 | small steps near the bottom of the valley |

Our run: best F1 at epoch 6, the lr was halved to 0.05 at epoch 11, stopped at epoch 16.
Every epoch is saved in `run_metrics` (with the lr), so the book can show exactly when the lr fell.

## Tuning: 5-fold CV grouped by domain

The grid of the proposal - 12 logistic settings and 9 forest settings, 45 seconds in all.
Inside a fold the logistic regression trains a fixed 60 epochs: early stopping would watch the
fold's test part, and then that part would help to choose - it would not be a test any more.

| lr \ reg | 0 | 0.001 | 0.01 | 0.1 |
|---|---|---|---|---|
| 0.001 | 0.720 | 0.720 | 0.720 | 0.717 |
| 0.01 | 0.749 | 0.749 | 0.746 | 0.732 |
| **0.1** | 0.751 | **0.752** | 0.748 | 0.735 |

(mean F1 at 0.5; the std is about 0.04). Strong L2 (0.1) pulls the weights to 0 and hurts -
on both train and validation.

| trees \ depth | 6 | 12 | no limit |
|---|---|---|---|
| 50 | 0.811 | 0.839 | 0.845 |
| **100** | 0.809 | 0.839 | **0.845** |
| 300 | 0.809 | 0.841 | 0.843 |

More trees after 100 change nothing; deeper trees help.

## Gini by hand

A node with 50 phishing and 50 legit: Gini = 1 - 0.5² - 0.5² = 0.5.
The question "has_suspicious_word > 0.5?" sends 45 URLs left (40 phishing, 5 legit) and 55
right (10 phishing, 45 legit):

    Gini(left)  = 1 - (40/45)² - (5/45)²  = 0.198
    Gini(right) = 1 - (10/55)² - (45/55)² = 0.298
    gain = 0.5 - (45/100 × 0.198 + 55/100 × 0.298) = 0.247

The tree takes the question with the biggest gain, then asks again on each side.

## Why the forest is better here

A tree can learn "long URL is bad **only if** it also has many dots" - an interaction. A
straight line (logistic) cannot. The price: the forest cannot say why ONE URL is suspicious,
so it is the comparison, not the model in the server.

## Common mistakes

- Normal KFold on the rows - the same domain in train and test of a fold.
- Tuning on the test part.
- Saying "the forest wins" without the std: 0.845 ± 0.034 vs 0.752 ± 0.042 - here the gap is real.
