# 05 · Tuning K, H and the learning rate

## What is tuned, and on what

| Setting | Values | Chosen |
|---|---|---|
| K | 20, 30, 40, 60, 80 | **40** |
| H | 0, 50, 100, 150 | **100** |
| K kind | same K / K by importance | **same K** |
| learning rate | 0.1, 0.3, 1.0 | **1.0** |
| epochs | early stopping, patience 50 | **124** |

For every pair (K, H) - 40 pairs with the two K kinds - the program:

1. runs Elo over all the matches with that K and H and keeps `d` of every match,
2. trains the softmax on 1995-2015 (with early stopping on 2016-2019),
3. measures log loss on 2016-2019.

The lowest wins. That takes about 75 seconds (Elo over 50,000 matches is 0.06 s; the softmax is
the slow part).

## The results

| K | H | K kind | validation log loss |
|---|---|---|---|
| **40** | **100** | same K | **0.8905** |
| 60 | 100 | same K | 0.8909 |
| 40 | 50 | same K | 0.8917 |
| 60 | 100 | by importance | 0.8921 |
| ... | | | |
| 20 | 0 | same K | 0.9048 |
| 20 | 0 | by importance | 0.9087 |

What to see:

- **H matters most.** Every H = 0 row is near the bottom. Ignoring home advantage is the biggest
  mistake.
- K between 40 and 60 is a flat valley: 0.8905 against 0.8909. Do not read much into the
  difference. K = 20 is clearly too slow.
- K by importance lost by a little. Our guess (World Cup × 1.5, Friendly × 0.5) may be the wrong
  numbers, or the idea does not help here. A grid over the importance numbers is future work.
- The learning rate hardly matters: 0.89048 / 0.89048 / 0.89047. With early stopping, all three
  end in the same place; 1.0 gets there fastest.

The chart `reports/grid.png` draws the validation loss against K, one line for every H.

## Why not choose on the test years?

Choosing is learning. If we tried the 40 pairs on 2020-2026 and took the best, the test score
would be the best of 40 tries - lucky, not honest. So: choose on validation, then measure the
test years once. The test loss (0.873) is even a bit **lower** than the validation loss (0.891) -
a sign that the years differ, not that we cheated.

## Check yourself

1. Why does every H = 0 row lose?
2. K = 40 and K = 60 differ by 0.0004. Would you trust that K = 40 is better? How could you check?
3. Where exactly does early stopping get its "validation loss"?
