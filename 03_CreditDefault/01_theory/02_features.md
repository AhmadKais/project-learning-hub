# 02 · Features: signed log, one-hot, scaling

## Why not use the 23 fields as they are?

Gradient descent takes one step for all the weights together. If one feature is in the millions
(a bill) and another is between -2 and 9 (a status), one learning rate is too big for the first and
too small for the second. And a few customers with huge bills would pull the model towards them.

## The signed log

The amounts (limit, 6 bills, 6 payments) are very skewed: most bills are a few thousand, some are
hundreds of thousands. A log shrinks the big ones - but `log(-590)` does not exist, and 590
customers have a negative bill. So:

```
signed_log(x) = sign(x) · log(1 + |x|)
```

| x | signed_log(x) |
|---|---|
| 0 | 0 |
| 9 | 2.303 |
| 999 | 6.908 |
| 250,000 | 12.429 |
| **-590** | **-6.382** |

It keeps the sign (a credit stays negative), 0 stays 0, and 250,000 is now only about twice 999.
`test_preprocessor` checks the negative case - it is in the proposal.

## One-hot

EDUCATION is a code, not an amount: "3" (high school) is not three times "1" (graduate school). So
it becomes four columns, one of them 1:

| EDUCATION | =graduate school | =university | =high school | =other |
|---|---|---|---|---|
| 2 | 0 | 1 | 0 | 0 |
| 5 | 0 | 0 | 0 | 1 |

The statuses PAY_0..PAY_6 stay numbers: 3 months late really is worse than 1.

## Trend features (made by hand)

The analysis showed that a delay that **grows** is dangerous. A line (logistic regression) cannot
see "growing" from six separate columns. So we give it three numbers:

| Feature | Formula | Example (PAY: 3, 0, 0, 0, 0, 0) |
|---|---|---|
| delay_trend | PAY_0 − mean(PAY_2..PAY_6) | 3 − 0 = 3 |
| months_late | how many of the 6 statuses are > 0 | 1 |
| bill_to_limit | BILL_AMT1 / LIMIT_BAL | 48,200 / 50,000 = 0.96 |

They help both models (validation AUC): logistic 0.7544 → **0.7685**, network 0.7754 → **0.7872**.
The network gains too: with 21,000 customers its hidden layer does not find these by itself.

## Sensitive fields: out by default

SEX, AGE and MARRIAGE can go in or out (`USE_SENSITIVE` in `config.py`). In the final model they are
**out** - [chapter 06](06_fairness_and_reasons.md) shows why. Without them: 19 + 4 + 3 = 26 features.

## Scaling - fitted on train only

Every feature becomes `(value − mean) / std`. The mean and std come **only from the training
customers**. If the validation and test customers took part, a little of them would leak into the
model. The same mean and std go into the bundle, so the server scales a new customer exactly like
the training did.

A feature whose std is 0 (all the same) gets std 1 - otherwise we divide by zero.

## In the code

`Preprocessor(cfg, trend, sensitive)` - `fit(X_train)`, `transform(X)`, `to_dict()` and
`from_dict()` for the bundle. `raw_features` makes the columns and their names in a fixed order.

## Mistakes we saw

- Scaling on all 30,000 customers before the split - a small leak, and the test number is no longer
  honest.
- `np.log(x + 1)` on the bills - NaN for every credit.
- One-hot with 7 columns for EDUCATION (0..6) - the model learns from codes nobody understands.

## Check yourself

1. What is signed_log(-9)?
2. Why is EDUCATION one-hot but PAY_0 a number?
3. A customer has PAY = 0, 0, 2, 2, 2, 2. What are delay_trend and months_late?
