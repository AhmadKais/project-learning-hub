# 6 · Tuning, learned weights and callbacks

## The grid

| setting | values |
|---|---|
| scaling | z-score, min-max |
| p | 1, 2 |
| alpha | 0, 0.5, 1 |
| k | 1, 3, 5 ... 31 |

Every combination is scored by inner cross-validation (mean macro-F1 and mean recall of high).

**The rule, fixed before looking:** take the best macro-F1; among all settings within **0.005**
of it (a difference that is only fold noise) choose the one with the **best recall of high
wines**. On all the data it chose z-score, p = 1, alpha = 0.5, k = 17 (F1 0.590, recall high
0.618).

## The shape of the k curve

- small k (1, 3): one mislabelled neighbour decides - the labels are noisy, so F1 is low
- large k: far wines join the vote and the small high grade is washed out
- in between (about 9-29) a flat top - which is why every fold chose a different k

The k sweep stops after 3 values of k without a better score (`EarlyStopping`, patience 3).

## Speed: one matrix per fold

The grid needs thousands of predictions. Instead of predicting wine by wine, `FoldDistances`
keeps the matrix D[i, j] = the powered distance from validation wine i to training wine j
(850 × 3,400 numbers), and `nearest()` finds the 31 nearest of every row once. Then every k and
every alpha is only a vote on the first k columns. The whole grid: **9 seconds**.

## Learning a weight for every feature

k-NN treats every feature the same. Coordinate search learns weights:

```
w = all 1;  best = score(w)
repeat (at most 5 rounds):
    for every feature i, for factor in 0, 0.5, 1.5, 2:
        try w[i] * factor; if score > best + 0.002: keep it
    no change in a whole round -> stop
```

The score is macro-F1 - not differentiable (counts of right and wrong), so no gradient: we
try. A weight that reaches 0 removes the feature: feature selection for free.

## The incremental trick

The distance is a **sum over features**. Changing only w_i changes only one term:

    D_new = D + (w_new − w_old) · |a_i − b_i| ** p

One pass over the matrix instead of twelve. 48 tries per round × 5 folds take about 30 seconds.
A test checks that the result equals computing D from scratch.

## What was learned - and an honest result

On all the wines: **chlorides × 2, density × 0** (F1 0.588 → 0.597). Density is mostly alcohol
and sugar in disguise (chapter 1): counting it again only adds noise.

But in the nested measurement, learned weights scored **0.582 against 0.583 for all-1**. Two
outer folds changed nothing; the other three each changed *different* features (residual sugar,
fixed acidity, chlorides + total SO2), and on their test folds this helped twice and hurt once -
on average nothing. **Weights that change from fold to fold are not real** - with 5,000 noisy
labels, uniform weights after z-scoring are already about right. The proposal expected this
could happen; the explanation is the result.

## Callbacks

Small objects called at the end of every round (weights) or epoch (network):

| callback | does | used in |
|---|---|---|
| `HistoryLogger` | keeps every round (and can save it to the database) | weights, network, `train.py` |
| `Checkpoint` | keeps the best state, not the last | weights, network |
| `EarlyStopping` | stops after `patience` steps without a gain bigger than `min_delta` | k sweep (3), weights (1 round, 0.002), network (10 epochs) |

The loop does not know what they do - it only asks `any(cb.stop for cb in callbacks)`. Adding a
new one (say, a live chart) needs no change in the loop: the Observer pattern.
