# CreditDefault - the data

- 30,000 customers, 0 bad rows, 23 fields
- 6,636 did not pay next month: **22.1%**. 'Everyone pays' is right 77.9% of the time.
- 590 customers have a negative bill this month (a credit).

## Default rate by education

| education | customers | default rate |
|---|---|---|
| graduate school | 10585 | 19.2% |
| high school | 4917 | 25.2% |
| other | 468 | 7.1% |
| university | 14030 | 23.7% |

## Default rate by age

| age | customers | default rate |
|---|---|---|
| 21-29 | 9618 | 22.8% |
| 30-39 | 11238 | 20.3% |
| 40-49 | 6464 | 23.0% |
| 50+ | 2680 | 25.3% |

## Default rate by sex

| sex | customers | default rate |
|---|---|---|
| female | 18112 | 20.8% |
| male | 11888 | 24.2% |

## Default rate by status this month (PAY_0: -2/-1/0 = no delay, 3 = 3 or more months late)

| status this month (PAY_0: -2/-1/0 = no delay, 3 = 3 or more months late) | customers | default rate |
|---|---|---|
| -2 | 2759 | 13.2% |
| -1 | 5686 | 16.8% |
| 0 | 14737 | 12.8% |
| 1 | 3688 | 33.9% |
| 2 | 2667 | 69.1% |
| 3 | 463 | 71.9% |

The status of this month says the most: two months late, and 69% of the customers do not pay.

Late payments growing (this month later than the 5 before): 29.1% of the customers, default rate 32.6% against 17.8%.

## The fields that move with default the most (correlation)

| field | correlation |
|---|---|
| PAY_0 | +0.325 |
| PAY_2 | +0.264 |
| PAY_3 | +0.235 |
| PAY_4 | +0.217 |
| PAY_5 | +0.204 |
| PAY_6 | +0.187 |
| LIMIT_BAL | -0.154 |
| PAY_AMT1 | -0.073 |

![](bill_log.png)
