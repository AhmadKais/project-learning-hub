# 2 · Scaling and distance

## Similar = close

A wine is a point with 12 coordinates. Two wines are similar when the distance between them is
small. The project uses the **weighted Minkowski distance**:

    d(a, b) = ( Σ w_i · |a_i − b_i| ** p ) ** (1/p)

- p = 1: Manhattan - the sum of the differences
- p = 2: Euclidean - Pythagoras
- w_i: the weight of feature i - 1 normally, 0 removes it, 2 counts it twice

📄 **By hand**: a = (1, 2, 3), b = (4, 6, 3), all weights 1.
p = 1: 3 + 4 + 0 = **7**. p = 2: √(9 + 16 + 0) = **5**. With w = (0, 1, 1), p = 1: 4 + 0 = **4**.

## Skip the root

√25 < √36 because 25 < 36: the root never changes which distance is smaller. To *rank*
neighbours we keep the p-th power (`powered`) and take the root only for the k that vote.

## Why scaling is not optional

| feature | typical values |
|---|---|
| chlorides | 0.01 - 0.6 |
| density | 0.987 - 1.04 |
| total SO2 | 6 - 440 |

Without scaling, a difference of 50 in total SO2 drowns everything: the distance is "total SO2
plus some noise". Measured on the first fold: k-NN on raw values gets **macro-F1 0.44**, with
z-scores **0.56**.

## Two scalers

**z-score** (`StandardScaler`): every column gets mean 0 and std 1.

    z = (x − mean) / std

**min-max** (`MinMaxScaler`): every column goes to 0..1.

    m = (x − min) / (max − min)

One extreme value squeezes min-max: chlorides go up to 0.61 while most are under 0.1, so most
wines end up between 0 and 0.15. z-score suffers less. Both are in the tuning grid - the data
decides.

📄 **By hand**: alcohol 9, 10, 11 → mean 10, std 0.816 → z = −1.22, 0, +1.22.
min-max → 0, 0.5, 1.

## The rule that matters most

The mean and the std are **learned from data**, so they are part of the model. They are computed
on the **training part only**, then used unchanged on the test part. Computed on all the data,
the test wines would have helped to scale themselves: leakage. Inside cross-validation this
means a new scaler in **every fold**.

On this data the leak is small (0.562 against 0.559 on the first fold) - 4,000 wines give
almost the same mean as 5,320. But the habit protects you when the data is small or the
learned thing is bigger, and a test checks it.

## A constant column

A column with std 0 would divide by 0. We set its std to 1: the column becomes all zeros and
simply does not count.
