# 06 · AUC, F1 and a threshold that costs money

## Words you need

| Word | Meaning |
|---|---|
| threshold (t) | the risk from which we say "will cancel" |
| precision | of the bookings we flagged, how many really cancelled |
| recall | of the bookings that cancelled, how many we flagged |
| baseline | a very simple method that the model must beat |

## The confusion matrix

The model gives a risk. With a threshold t we say "will cancel" when risk >= t.

| | really cancelled | really came |
|---|---|---|
| we said "cancel" | TP - caught it | FP - false alarm |
| we said "comes" | FN - missed it | TN - fine |

Network, test months, t = 0.5:

| | cancelled | came |
|---|---|---|
| said "cancel" | 6,949 | 1,629 |
| said "comes" | 4,515 | 14,766 |

    accuracy  = (TP + TN) / all      = 21,715 / 27,859 = 77.9%
    precision = TP / (TP + FP)       = 6,949 / 8,578   = 0.810   ("when we say cancel, how often right")
    recall    = TP / (TP + FN)       = 6,949 / 11,464  = 0.606   ("how many cancellations we catch")
    F1        = 2PR / (P + R)        = 0.693

## AUC - one number for all thresholds

Take one random cancelled booking and one random booking that came. AUC is the chance that the
model gave the cancelled one the higher risk. 0.5 = coin, 1.0 = perfect. It does not depend on
the threshold, so it is good for comparing models. The network: **0.872**.

How to compute it fast: sort all risks, give each its rank (1 = lowest; ties get the average
rank), then

    AUC = (sum of the ranks of the cancelled - n1*(n1+1)/2) / (n1 * n0)

Example: kept risks 0.1, 0.4; cancelled risks 0.35, 0.8. Ranks: 0.1->1, 0.35->2, 0.4->3, 0.8->4.
Sum for cancelled = 2 + 4 = 6. AUC = (6 - 3) / (2*2) = **0.75**.

## The threshold: 0.5 is not holy

The two mistakes do not cost the same:

| Mistake | What happens | Price in the project |
|---|---|---|
| FN - missed cancellation | a room stays empty | 100 € |
| FP - false alarm, room sold twice | a guest has no room, the hotel pays | 300 € |

    cost(t) = FN(t) * 100 + FP(t) * 300

Try t = 0.01, 0.02, ..., 0.99 on the **validation** months and keep the cheapest:

| t | 0.30 | 0.50 | 0.70 | 0.80 | **0.86** | 0.90 | 0.95 |
|---|---|---|---|---|---|---|---|
| cost (€) | 506,000 | 373,600 | 307,100 | 286,100 | **283,900** | 286,800 | 296,900 |

A false alarm costs 3 times more, so the cheapest threshold is high: only flag bookings that
are almost sure to cancel. On the test months at t = 0.86: precision **0.945** (very few
false alarms) but recall 0.311. A hotel with other prices gets another threshold - that is why
the prices are settings on the training screen.

## Simple baselines - always compare

| Model | Test accuracy |
|---|---|
| "nobody cancels" | 58.8% |
| rule: non-refundable deposit or more than 100 days ahead | 59.5% |
| logistic regression | 76.3% |
| network | 77.9% |

Your proposal promises +15 points over the rule: 77.9 - 59.5 = **18.4** points.

## In real life

Airlines overbook in exactly this way: they predict no-shows and choose how many seats to
oversell by comparing the price of an empty seat with the price of compensating a passenger.

## Common mistakes

- Reporting only accuracy: "nobody cancels" already gets 58.8%.
- Choosing the threshold on the test set.
- Forgetting that the threshold depends on the prices - a new hotel needs a new threshold.

## Check yourself

1. Why choose t on validation and not on test? (test must stay unseen)
2. If a false alarm cost only 50 €, would t go up or down? (down - false alarms are cheap)

Lessons: [`03_confusion_matrix_metrics`](../../lessons/03_confusion_matrix_metrics/LESSON.md) ·
[`04_threshold_roc`](../../lessons/04_threshold_roc/LESSON.md) ·
[`17_feature_weights`](../../lessons/17_feature_weights/LESSON.md)
