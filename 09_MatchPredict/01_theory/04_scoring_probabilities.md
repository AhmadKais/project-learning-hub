# 04 · Scoring probabilities

## Accuracy is not enough

Model A says 34% / 33% / 33% and the home team wins. Model B says 90% / 5% / 5%. Both "picked"
home - both get the same accuracy. But B was much more useful. And if B says 90% for home wins
that happen only half the time, B is dangerous: a journalist would write "almost sure".

So we score **probabilities**.

## Log loss (the main score)

```
log loss = mean of −ln p_true
```

| The model gave the true outcome | −ln p |
|---|---|
| 0.9 | 0.105 |
| 0.5 | 0.693 |
| 1/3 (knows nothing) | 1.099 |
| 0.1 | 2.303 |
| 0.01 | 4.605 |

Being sure and wrong costs a lot. Lower is better.

## Brier score

```
Brier = mean of Σ_c (p_c − onehot_c)²
```

p = [0.5, 0.3, 0.2], the home team won → (0.5)² + 0.3² + 0.2² = 0.38. Between 0 (perfect) and
2. It punishes a sure mistake less than log loss.

## The baselines

A model must beat simple rules, or it has learned nothing:

| Model | What it knows | Test log loss | Brier | Accuracy |
|---|---|---|---|---|
| frequencies | only how often each outcome happened (48.9% / 23.3% / 27.8%) | 1.0507 | 0.6337 | 47.7% |
| Elo + fixed draw | E from Elo, always 23.3% draws | 0.8939 | 0.5248 | 60.4% |
| **Elo + softmax** | learns home/draw/away from d | **0.8726** | **0.5131** | **60.4%** |

The targets in the proposal: log loss ≤ 0.90 (yes, 0.873) and accuracy ≥ 57% (yes, 60.4%).
Notice: the two Elo models have the **same accuracy** - they pick the same favourite. Only log
loss and Brier see that softmax's probabilities are better. That is exactly why log loss is the
main score.

## Calibration

A model is **calibrated** if, of all the matches where it says 70% home win, about 70% really end
in a home win. To check: cut p(home) into 10 bins and compare.

| p(home) | matches | predicted | real |
|---|---|---|---|
| 0.0-0.1 | 350 | 0.057 | 0.046 |
| 0.3-0.4 | 844 | 0.347 | 0.320 |
| 0.5-0.6 | 795 | 0.549 | 0.516 |
| 0.7-0.8 | 828 | 0.749 | 0.713 |
| 0.9-1.0 | 302 | 0.935 | 0.944 |

The points lie close to the diagonal, a little below it: in the test years the model is **2-4
points too sure of the home team** in the middle bins. At home grounds the share of home wins
did not drop (51% in train and in test). Over all matches, away wins went up from 27.8% to 29.5%
and draws went down from 23.3% to 22.8%. Finding the real cause is a good question for the book.

## Fair to every continent?

The same model, measured apart (test years, by the home team's continent):

| Continent | Matches | Log loss | Accuracy |
|---|---|---|---|
| South America | 370 | 0.790 | 64.9% |
| Asia | 1,376 | 0.834 | 62.6% |
| Europe | 2,112 | 0.867 | 60.9% |
| North America | 1,083 | 0.881 | 59.8% |
| Oceania | 137 | 0.902 | 62.8% |
| Africa | 1,553 | 0.926 | 56.5% |

Africa is the hardest: many teams of close strength, and fewer matches against other continents,
so the ratings are less sure. Oceania has only 137 matches - too few to be sure of anything.

Friendlies against tournaments: 0.896 against **0.865**. As expected, friendlies are harder:
coaches try new players and the result says less about strength.

## The test years are opened once

Everything above was measured **once**, after K, H, the learning rate and the epochs were chosen
on 2016-2019. If you look at the test score, change something, and look again, the test years
become validation years and the number is no longer honest.

## Check yourself

1. Why do the two Elo models have the same accuracy but different log loss?
2. A model says 99% for a home win, and the away team wins. What is its loss on that match?
3. What would the calibration curve look like for a model that is too sure of itself?
