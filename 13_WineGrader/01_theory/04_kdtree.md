# 4 · The k-d tree: searching without measuring everything

## The idea

A linear search measures the distance to all 4,255 training wines. A **k-d tree** cuts the space
in two again and again, so whole regions can be skipped.

**Building** (`split`): choose the feature with the widest spread, sort the wines by it, cut at
the middle *position*. The value there is the **median**. Left half, right half, repeat, until a
part has at most 16 wines (a **leaf**).

Cutting by position (not by value) always halves the wines - even when many have the same value
(think of `is_red`: only 0 and 1).

## Searching

1. Go down to the leaf where the new wine would be; measure the wines there.
2. Coming back up, at every cut ask: **could the other side hold a wine closer than the k-th
   best I have?**
3. The closest any wine on the other side can be is the distance to the cut line:

       gap = w[axis] · |v[axis] − median| ** p

   If the gap is bigger than the worst of the k best, the whole other side is **pruned**.

With weights the gap is multiplied by the weight of that feature - otherwise the pruning would
be wrong. A weight of 0 gives spread 0: that feature is never chosen for a cut.

📄 **2 features, k = 1**: the best so far is at distance 0.3. The cut is at alcohol = 11, our wine
has alcohol 10.2, weight 1, p = 1. gap = 0.8 > 0.3 → everything with alcohol ≥ 11 is skipped.

## The heap

The k best so far are kept in a heap of `(-distance, -row)`: Python's heapq keeps the smallest
first, so the minus signs put the **worst** of the k at `heap[0]`. A new wine replaces it only
if it is closer - or as close with a smaller row number, the same order as the linear search.
That is what lets the test demand *exactly* the same neighbours on 1,000 queries.

## Does it pay? The curse of dimensionality

Measured in `evaluate.py` (k = 15, the first fold):

| features | share of the wines the tree must measure |
|---|---|
| 2 | 2.2% |
| 4 | 20.1% (target: under 25%) |
| 6 | 41.5% |
| 8 | 65.4% |
| 10 | 90.7% |
| 12 | 98.1% |

In 12 dimensions almost every wine is "about as far" as the k-th neighbour, so almost no side
can be pruned. And in Python every node costs time, while the linear search is one NumPy line:

| | distances per query | median time |
|---|---|---|
| linear | 4,255 | 0.66 ms |
| k-d tree | 4,177 | 7.83 ms |

**The decision, from the measurement:** the server uses the linear search
(`SERVER_INDEX = "linear"`). The tree stays as a correct, tested component, and the pruning curve
is a result in the book. That is the point of the stage: measure, do not assume.
