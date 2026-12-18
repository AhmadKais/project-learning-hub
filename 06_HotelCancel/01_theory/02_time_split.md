# 02 · Testing on the future - the split by time

## Words you need

| Word | Meaning |
|---|---|
| train set | the bookings the model learns from |
| validation set | bookings used to choose settings (epochs, threshold) |
| test set | bookings used once, at the end, for the honest number |
| drift | the world changes over time, so old data is a bit different from new data |

## The story

You want to know how well the model will work **next spring**. So you must test it on bookings
it has never seen **and that come after** everything it learned from. A random split mixes
2017 bookings into the training set - the model peeks at the future.

## The split

| Part | Arrival months | Bookings | Cancel rate |
|---|---|---|---|
| train | July 2015 - December 2016 | 78,703 | 36.2% |
| validation | January - March 2017 | 12,828 | 33.4% |
| test | April - August 2017 | 27,859 | 41.2% |

```mermaid
flowchart LR
    T[train 2015-2016<br/>learn the weights] --> V[validation Jan-Mar 2017<br/>early stopping, threshold]
    V --> X[test Apr-Aug 2017<br/>the honest number - used once]
```

`year_month()` turns 2016 + "March" into 201603, so `TimeSplit.indexes()` only needs `<` and `>=`.

## Why the numbers differ

The same logistic regression (10 epochs) measured two ways - the button "Random vs time
split" on the training screen, or `python train.py compare`:

| Split | Accuracy | AUC |
|---|---|---|
| random 70/15/15 | 82.1% | 0.898 |
| by time (honest) | 76.7% | 0.863 |

The random split looks 5 points better. It is **optimistic**: the world changed between the
periods (the cancel rate rose from 36% to 41%) and the random split hides that.
Your book reports the time-split number, and shows the random one only to explain this.

## Rules

1. Everything that is **learned** (country list, mean, std, weights, threshold) is learned on
   **train** (or validation for the threshold) - never on test.
2. The test set is used **once**, at the end.
3. Report both splits, but trust the time split.

## In real life

Weather forecasts, stock prices, hotel demand: everything in time is tested on the future.
Kaggle competitions about time always keep the last weeks as the hidden test.

## Each hotel alone

A model could cheat in a quieter way: learn only "City Hotel = cancel" (the city hotel cancels
more). So `train_run` also measures each hotel alone. The network: City Hotel AUC 0.876 (cancel
rate 43.9%), Resort Hotel AUC 0.866 (35.1%). Both are good, so the model learned more than the
hotel name.

## Common mistakes

- Shuffling before splitting - then it is a random split again.
- Choosing epochs or the threshold by looking at the test numbers.
- Fitting the encoder on all the data "because it is easier".

## Check yourself

1. Why not choose the threshold on the test set? (it would be tuned to the test - no longer honest)
2. The rate rose to 41% in the test months. What does that do to a model trained at 36%? (it
   gives risks that are a bit too low; the threshold and retraining help)

Lesson: [`lessons/05_cross_validation_leakage`](../../lessons/05_cross_validation_leakage/LESSON.md)
