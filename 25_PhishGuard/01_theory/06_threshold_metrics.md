# 06 · Precision, recall and the threshold

## Words you need

| Word | Meaning |
|---|---|
| precision | of the URLs we flagged, how many were phishing: TP / (TP + FP) |
| recall | of the phishing URLs, how many we caught: TP / (TP + FN) |
| F1 | 2PR / (P + R) |
| AUC | the chance a random phishing URL gets a higher p than a random real one |
| PR curve | precision against recall for every threshold |

## The rule of the proposal

**The lowest threshold whose precision on validation is at least 0.90.** Too many false
alarms and the user ignores the system - then it is worth nothing. Among the thresholds that
keep precision ≥ 0.90, the lowest one catches the most phishing.

The logistic model on validation:

| t | precision | recall | F1 |
|---|---|---|---|
| 0.50 | 0.802 | 0.761 | 0.781 |
| 0.60 | 0.878 | 0.669 | 0.759 |
| 0.66 | 0.895 | 0.609 | 0.725 |
| **0.67** | **0.901** | **0.596** | 0.718 |
| 0.70 | 0.911 | 0.555 | 0.690 |
| 0.80 | 0.939 | 0.471 | 0.627 |

The chosen t = 0.67. Note F1 is highest at 0.50 - "maximise F1" would be a different policy,
one that treats both mistakes as equal.

## The test part - opened once

| | t | TP | FP | FN | TN | precision | recall | AUC |
|---|---|---|---|---|---|---|---|---|
| logistic | 0.67 | 430 | 53 | 329 | 712 | 0.890 | 0.567 | 0.855 |
| forest | 0.69 | 523 | 44 | 236 | 721 | 0.922 | 0.689 | 0.919 |

The logistic precision is 0.890 - under 0.90 - although it was 0.901 on validation. The test
domains are different sites: a threshold chosen on one set of domains does not move perfectly
to another. This is the honest result; it must not be "fixed" by choosing t on the test part.

## False alarms that teach something

`https://accounts.google.com/signin/v2/identifier?...` gets p = 0.96. The real Google sign-in
page has every lure word (signin, account) and a long query. A model that sees only the address
cannot know Google is Google - the proposal's whitelist idea (future work) answers this.

## Common mistakes

- Reporting accuracy (74.9% for logistic hides 329 missed phishing URLs).
- Choosing the threshold that looks best on the test part.
- Thinking a precision floor on validation is a promise on new data.
