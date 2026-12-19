# 06 · "Unknown person" and "Not a face"

## Words you need

| Word | Meaning |
|---|---|
| stranger | a person the model never saw |
| t_prob | the confidence threshold: under it -> "Unknown person" |
| t_face | the reconstruction-error threshold: over it -> "Not a face" |
| trade-off | rejecting more strangers means rejecting more known people too |

## Why a threshold is needed

Softmax always picks one of the 40 people - also for a stranger, and also for a wall. Two
questions, **in this order**:

1. **Is it a face?** First the face detector; then the reconstruction error. A face is rebuilt
   well from 50 eigenfaces; noise is not.
2. **Do I know this person?** The biggest probability must be at least t_prob.

## Choosing t_prob honestly: the stranger experiment

You cannot measure stranger rejection with people the model knows. So:

| group | people | used for |
|---|---|---|
| known | 30 | train / validation / test, like before |
| validation strangers | 5 | choosing t_prob |
| test strangers | 5 | measuring - never seen before |

The rule: on validation, **the threshold that rejects the most strangers while accepting at
least 90% of the known**. It came out t_prob = 0.369. On the test part:

| t_prob | known accepted | strangers rejected |
|---|---|---|
| 0.20 | 0.95 | 0.58 |
| 0.30 | 0.92 | 0.90 |
| **0.369** | **0.88** | **0.96** |
| 0.60 | 0.77 | 0.98 |
| 0.80 | 0.50 | 1.00 |

Target: ≥ 80% of strangers rejected AND ≥ 85% of the known accepted - a pair, because one cannot
be improved without hurting the other. Over 5 different splits: 0.864 ± 0.108 rejected - one
split rejected only 0.66. With 5 strangers, one hard stranger changes everything. Report it.

## Not a face

t_face = 2 x the biggest error of a real validation face = 0.0494.

| input | the error alone | detector + error |
|---|---|---|
| 40 noise pictures | all rejected | all rejected |
| 20 smooth ramps | **none rejected** | all rejected |

A brightness ramp looks like the first "light" eigenfaces and is rebuilt well - the proposal
predicted it. That is why the face detector is the first line of defence.

## The price you pay

Through the whole path (detector + error + threshold), a known test photo gets its right name
85% of the time: 4% are lost at the detector, the rest are "Unknown" or wrong. An entry station
prefers "please take the photo again" over letting a stranger in.

## Common mistakes

- Choosing t_prob on the test strangers.
- Checking the probability before the face question - a wall gets a name.
- One number for rejection ("96%!") without the known-accepted number next to it.
