# 5 · Measuring honestly

## Accuracy lies here

"Always medium" is right on 44% of the wines and never finds a high one. So we use:

- **precision** of a grade: of the wines we called high, how many are high?
- **recall** of a grade: of the high wines, how many did we find?
- **F1** = 2 · P · R / (P + R)
- **macro-F1** = the average F1 of low, medium and high - every grade counts the same.

📄 **By hand**: true = (L, L, M, M, H, H), predicted = (L, M, M, M, H, L).

| | P | R | F1 |
|---|---|---|---|
| low | 1/2 | 1/2 | 0.50 |
| medium | 2/3 | 2/2 | 0.80 |
| high | 1/1 | 1/2 | 0.67 |

macro-F1 = (0.50 + 0.80 + 0.67) / 3 = **0.656**. Accuracy = 4/6 = 0.667.

"Always medium" on the real shares: F1 of medium = 2 · 0.44 · 1 / 1.44 = 0.61, the others 0 →
**macro-F1 0.20**. That is the floor.

## The confusion matrix

Rows are the true grade, columns the prediction. All 5 test folds of k-NN:

| true \ predicted | low | medium | high |
|---|---|---|---|
| low | 1,327 | 560 | 101 |
| medium | 615 | 1,223 | 485 |
| high | 51 | 374 | 584 |

Low and high are almost never mixed up (101 and 51). Almost every mistake involves medium -
the tasters' "6" is a fuzzy middle.

## Stratified folds

Five folds, and every fold keeps the shares of the whole data (19% high). `stratified_kfold`
shuffles each grade separately and deals its wines to the folds like cards: 0, 1, 2, 3, 4, 0 ...
Without it a fold could get 15% high wines and its F1 would be noise.

## Nested cross-validation

If k, p, alpha and the weights are chosen by the same folds that report the score, the score is
too good: we picked the setting that happened to suit *those* wines.

```
outer: 5 folds. For each:
    the test fold is put away - nothing may touch it
    inner: 5 folds of the training part only
        -> choose scaling, p, alpha, k   (tuning)
        -> learn the weights
    fit on the whole training part, predict the test fold once
report: the mean and std of the 5 outer scores
```

| | macro-F1 |
|---|---|
| not nested (chosen and reported on the same folds) | 0.590 |
| **nested** | **0.582 ± 0.017** |

The gap is small here, but only the nested number is honest. A test (`test_evaluation.py`) spies
on the tuning and checks that no test row ever reaches it.

## The results (nested, same folds for every model)

| model | macro-F1 | accuracy | recall high |
|---|---|---|---|
| always medium | 0.203 | 0.437 | 0.00 |
| class centres | 0.491 | 0.495 | 0.68 |
| k-NN, raw values | 0.487 | 0.499 | 0.43 |
| k-NN, scaled | 0.583 | 0.590 | 0.58 |
| **k-NN, scaled + learned weights** | **0.582** | **0.589** | **0.58** |
| softmax | 0.538 | 0.543 | 0.68 |
| network | 0.570 | 0.573 | 0.70 |

Every target of the proposal is met: macro-F1 ≥ 0.55, recall of high ≥ 0.55, 15 points of
accuracy over "always medium" (target 10), +0.09 F1 over the centres (target 0.05). Red wines
0.609 accuracy, white 0.582.
