# 1 · The data, and what to trust

The data is **Wine Quality** from the UCI repository (Cortez et al., 2009, CC BY 4.0):
1,599 red and 4,898 white Portuguese "Vinho Verde" wines, 11 lab values and a tasting score
0-10 (the median of at least three experts). It is already in `data/`.

## From score to grade

| quality | grade | wines (after removing copies) |
|---|---|---|
| 3, 4, 5 | low | 1,988 (37.4%) |
| 6 | medium | 2,323 (43.7%) |
| 7, 8, 9 | high | 1,009 (19.0%) |

Why three grades and not seven scores? Scores 3 and 9 have almost no wines - nothing to learn
from. Two grades ("good / not good") would lose the middle. Three grades are big enough to
learn and still mean something to a winery.

## Trap 1: exact copies

**1,177 rows (18.1%) are exact copies of other rows** - same 11 values, same colour, same score.
For k-NN this is a trap: if one copy is in training and the other in the test, the nearest
neighbour is at distance **0** with the right answer. The score goes up, and nothing was learned.
Measured on one fold: 1-NN accuracy **0.662 with the copies, 0.550 without** - 11 points of
pure illusion.

📄 **The rule:** find copies (`find_duplicates`) **before any split**, keep them in the database
with `dup_of` pointing to the first copy, and never let them into training (`training_set` takes
only `dup_of IS NULL`). So we can still say how many there were.

## Trap 2: values that cannot be

A row with pH 15 or a negative concentration is a broken row, not a strange wine. `check_row`
refuses values outside physical ranges (`config.RANGES`), with the line number and the reason.
A value far from the others but possible - **72 values more than 5 std from the mean** - is
*reported, not deleted*: an unusual wine is information.

## Trap 3: two kinds of bias

- **Colour**: 3 of 4 wines are white (3,961 white, 1,359 red). A model may learn mostly white
  wine. So the results are reported for red and white separately.
- **Grade**: high wines are only 19%. A model that always says "medium" is right 44% of the time
  and learns nothing. That is why accuracy is not our main score (chapter 5).

## What the analysis predicts

Correlation of each feature with the quality score (from `analyse.py`):

| feature | correlation |
|---|---|
| alcohol | +0.47 |
| density | -0.33 |
| volatile acidity | -0.27 |
| chlorides | -0.20 |
| the other 7 | between -0.10 and +0.10 |

So alcohol should matter most, and pH, sulphates and SO2 little. Later the learned weights are
compared with this guess - one of the results of the book.

⚠️ density and alcohol are strongly related (alcohol is lighter than water). Two features that
say the same thing count twice in a distance - remember this when density gets weight 0.
