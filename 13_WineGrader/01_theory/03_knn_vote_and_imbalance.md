# 3 · k-NN: the vote and the rare grade

## The algorithm

1. Keep all the training wines (that is the whole "training").
2. A new wine arrives: find the k nearest training wines.
3. They vote. The grade with the most votes wins.

It works because wines with similar chemistry often taste similar. Cover and Hart (1967) proved
that with enough data, the error of 1-NN is at most twice the best possible error.

## Closer votes louder

    vote = 1 / (distance + ε)        ε = 0.000000001

📄 **k = 3**

| neighbour | grade | distance | vote |
|---|---|---|---|
| 1 | high | 0.10 | 10.0 |
| 2 | medium | 0.90 | 1.1 |
| 3 | medium | 1.00 | 1.0 |

high 10.0, medium 2.1 → **HIGH**. Confidence = the winner's share = 10.0 / 12.1 = **0.83**.

⚠️ A wine that is *exactly* in the database (distance 0) gets a vote of a billion - it decides
alone, and the confidence is 100%. You will see this when you grade a wine copied from the UCI
file. For a truly new wine it does not happen.

## The rare grade

44% of the wines are medium and 19% high. In a mixed neighbourhood medium wins by numbers alone.
The correction divides every vote by the share of its grade to the power **alpha**:

    vote = 1 / (d + ε) / prior[grade] ** alpha

| alpha | what happens |
|---|---|
| 0 | no correction |
| 0.5 | a high vote is worth √(0.44 / 0.19) = 1.5 medium votes |
| 1 | full correction: 2.3 medium votes |

📄 **The tie example**: prior = (0.4, 0.4, 0.2), alpha = 1, three neighbours at distance 1:
medium, medium, high. medium = 1/0.4 + 1/0.4 = 5, high = 1/0.2 = 5. A tie!

## Ties

The same input must always give the same answer. A tie goes to **the grade of the nearest
neighbour** (if it is in the tie) - in the example above, medium.

## What alpha costs (first fold, z-score, k = 15, p = 1)

| alpha | macro-F1 | recall low | recall medium | recall high |
|---|---|---|---|---|
| 0 | 0.565 | 0.57 | 0.61 | 0.49 |
| 0.5 | 0.562 | 0.59 | 0.51 | 0.62 |
| 1 | 0.536 | 0.62 | 0.39 | 0.71 |

Alpha does not raise macro-F1 much - it **moves** recall from medium to high. The proposal cares
about finding the good wines, so the tuning rule (chapter 6) prefers the setting with the best
recall of high wines among those almost as good in F1.

## The answer is an explanation

`explain(v)` returns a `Prediction`: the grade, the confidence and the k neighbours as
(row, grade, distance). The lab window shows the 5 nearest feature by feature - the user sees
*why*. A neural network cannot do that so simply.

## Cost

Nothing to train. A prediction measures the distance to every one of N wines: O(N · d) -
about 50,000 operations, **0.7 ms** with NumPy. Cheap for one wine, expensive for the millions
of predictions of tuning - chapter 6 shows the trick.
