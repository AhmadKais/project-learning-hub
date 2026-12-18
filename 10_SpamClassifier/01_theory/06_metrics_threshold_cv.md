# 06 · Metrics, the threshold and cross-validation

## Words you need

| Word | Meaning |
|---|---|
| precision | of the messages we called spam, how many are spam: TP / (TP + FP) |
| recall | of all the spam, how much we caught: TP / (TP + FN) |
| F1 | 2PR / (P + R) - one number for both |
| AUC | the chance that a random spam gets a higher p than a random ham |
| threshold t | call spam when p >= t |
| k-fold CV | split into k parts, each part is the test once, report mean ± std |

## The confusion matrix of our Naive Bayes (test part)

|  | predicted ham | predicted spam |
|---|---|---|
| **real ham** | TN 676 | FP 2 |
| **real spam** | FN 5 | TP 93 |

precision = 93 / 95 = 0.979 · recall = 93 / 98 = 0.949 · F1 = 0.964

Accuracy would be (676 + 93) / 776 = 99.1% - it hides everything. "Always ham" gets 87.4%.

## Choosing the threshold

The proposal's rule: **the highest recall with precision >= 0.98, on the validation part**.

| t | precision (val) | recall (val) |
|---|---|---|
| 0.50 | 0.968 | 0.918 |
| 0.55 | 0.978 | 0.918 |
| **0.56** | **0.989** | **0.908** |
| 0.70 | 1.000 | 0.908 |
| 0.80 | 1.000 | 0.878 |
| 0.90 | 1.000 | 0.857 |

Try every t from 0.50 to 0.99 in steps of 0.01, keep those with precision >= 0.98, take the
one with the most recall (on a tie, the first one: 0.56 and 0.70 both have recall 0.908).
We never go under 0.50: that would call "spam" a message the model
thinks is more likely ham.

## The floor on 98 spam is fragile

The validation and test parts have 98 spam each. With ~95 messages called spam, ONE false
alarm moves precision by 1%. Our test result 0.979 is 2 false alarms instead of 1:

- "Are you free now? can i call now?" (free + call + now)
- "Dhoni have luck to win some big title. so we will win:)" (win twice)

Both are real ham with spam words - a good example for the book.

## Cross-validation: mean ± std

One split gives one number - lucky or unlucky. 5-fold CV on train + validation:

| model | precision | recall | F1 | AUC |
|---|---|---|---|---|
| Naive Bayes | 0.979 ± 0.016 | 0.897 ± 0.028 | 0.936 ± 0.012 | 0.988 ± 0.002 |
| LogReg | 0.984 ± 0.004 | 0.897 ± 0.023 | 0.939 ± 0.011 | 0.994 ± 0.004 |

The std of F1 is about 0.01: the difference between the models (0.003) is smaller than the
noise. Honest conclusion: **the two models are equally good on this data**.

Inside every fold we fit the vocabulary again and choose the threshold on an inner
validation part - otherwise the fold's test leaks in.

## AUC by ranks

Sort all p. AUC = (sum of the spam ranks - n1(n1+1)/2) / (n1 × n0). AUC does not depend on
the threshold, so it compares the models before t is chosen.

## Common mistakes

- Choosing t on the test part.
- Reporting only accuracy.
- Saying "LogReg is better" because 0.939 > 0.936 without looking at the std.
