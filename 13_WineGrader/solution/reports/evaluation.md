# WineGrader - evaluation

5320 wines after removing 1177 exact copies. Nested cross-validation, 5 outer folds x 5 inner folds, 2.5 minutes.

## The models on the same folds

| model | macro-F1 | accuracy | recall (high) | µs per wine |
|---|---|---|---|---|
| majority | 0.203 ± 0.000 | 0.437 ± 0.000 | 0.000 ± 0.000 | 0.0 |
| centroid | 0.491 ± 0.016 | 0.495 ± 0.017 | 0.683 ± 0.027 | 0.3 |
| knn-unscaled | 0.487 ± 0.017 | 0.499 ± 0.018 | 0.433 ± 0.035 | 688.1 |
| knn-uniform | 0.583 ± 0.020 | 0.590 ± 0.020 | 0.584 ± 0.069 | 677.2 |
| knn-weighted | 0.582 ± 0.017 | 0.589 ± 0.018 | 0.579 ± 0.055 | 678.0 |
| softmax | 0.538 ± 0.024 | 0.543 ± 0.024 | 0.678 ± 0.033 | 0.2 |
| mlp | 0.570 ± 0.022 | 0.573 ± 0.021 | 0.701 ± 0.031 | 0.5 |

Not nested (settings chosen on the reported folds): macro-F1 0.590 - nested: 0.582.

## What every outer fold chose

| fold | scaling | p | alpha | k | network | weights changed |
|---|---|---|---|---|---|---|
| 0 | zscore | 1 | 0.5 | 15 | H=16 lr=0.1 dropout=0 | none |
| 1 | minmax | 1 | 0 | 9 | H=32 lr=0.05 dropout=0 | residual_sugar x2 |
| 2 | zscore | 1 | 0.5 | 17 | H=32 lr=0.05 dropout=0 | fixed_acidity x2 |
| 3 | zscore | 1 | 0.5 | 13 | H=16 lr=0.1 dropout=0.2 | none |
| 4 | minmax | 1 | 0.5 | 29 | H=64 lr=0.1 dropout=0 | chlorides x1.5, total_so2 x2 |

## k-NN with learned weights: the confusion matrix (all 5 test folds)

| true \ predicted | low | medium | high |
|---|---|---|---|
| low | 1327 | 560 | 101 |
| medium | 615 | 1223 | 485 |
| high | 51 | 374 | 584 |

## Red and white

| type | wines | accuracy |
|---|---|---|
| white | 3961 | 0.582 |
| red | 1359 | 0.609 |

## Does the k-d tree pay?

Same neighbours as the linear search: 1000 of 1000 queries.

| index | distances per query | median ms |
|---|---|---|
| linear | 4255 | 0.60 |
| k-d tree | 4177 | 7.32 |

| features kept | share of the wines the tree looks at |
|---|---|
| 2 | 2.2% |
| 4 | 20.1% |
| 6 | 41.5% |
| 8 | 65.4% |
| 10 | 90.7% |
| 12 | 98.1% |

scikit-learn KNeighborsClassifier, same k and p, uniform weights: 100.0% of the predictions are the same.

![k](figures/k_curve.png)

![pruning](figures/pruning.png)

![network](figures/network_curves.png)
