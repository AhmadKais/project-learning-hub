# 01 · The data

## The dataset

**Default of Credit Card Clients** (I-Cheng Yeh and Che-hui Lien, 2009), UCI Machine Learning
Repository, CC BY 4.0. 30,000 credit-card customers of a bank in Taiwan, April to September 2005.
The data is already anonymous: no names, no ID numbers - only an ID 1..30,000.

The UCI file is an Excel sheet whose columns are called X1..X23. Our copy
(`data/credit_default.csv`) is the same rows as CSV, with the original names:

| Field | What | Values |
|---|---|---|
| LIMIT_BAL | the credit limit (NT dollars) | 10,000 - 1,000,000 |
| SEX | 1 male, 2 female | |
| EDUCATION | 1 graduate school, 2 university, 3 high school | also 0, 4, 5, 6 (not explained) |
| MARRIAGE | 1 married, 2 single | also 0, 3 (not explained) |
| AGE | years | 21 - 79 |
| PAY_0, PAY_2 ... PAY_6 | the status in September, August ... April | -2, -1, 0 = no delay; 1..9 = months late |
| BILL_AMT1 ... BILL_AMT6 | the bill in September ... April | can be **negative** (the bank owes him) |
| PAY_AMT1 ... PAY_AMT6 | what he paid in September ... April | ≥ 0 |
| DEFAULT | 1 = did not pay in October | the answer |

(There is no PAY_1. The dataset jumps from PAY_0 to PAY_2 - keep the names as they are.)

## Checking every row

`read_customers` refuses a file with the wrong columns. Every line must be whole numbers, every
field inside its range (`RANGES` in `ml/loader.py`), DEFAULT 0 or 1. A bad line is reported with its number -
"line 3: AGE = 150 is outside 18..100" - never silently dropped. Our file has 0 bad lines.

## Codes nobody explained

EDUCATION has 0, 4, 5, 6 (468 customers in total); MARRIAGE has 0 and 3. The paper does not say
what they are. We do not guess: they all become **"other"** (`clean_codes`), and the book says so.

## What the data says

| This month's status (PAY_0) | Customers | Did not pay |
|---|---|---|
| -2 / -1 / 0 (no delay) | 23,182 | 13-17% |
| 1 month late | 3,688 | 33.9% |
| **2 months late** | 2,667 | **69.1%** |
| 3 or more | 463 | 71.9% |

The status of this month says the most. Two months late, and 69% do not pay.

- **Late payments growing** (this month later than the mean of the 5 before): 29.1% of the
  customers, and 32.6% of them do not pay - against 17.8% of the others. This is why we make the
  trend features in [chapter 02](02_features.md).
- **Higher limit, lower risk**: the correlation of LIMIT_BAL with DEFAULT is -0.154. The bank gives
  big limits to customers it trusts.
- **590 customers have a negative bill** this month. A normal log cannot take them - see the signed
  log.
- By sex: men 24.2%, women 20.8%. By age: 20.3% (30-39) to 25.3% (50+). We come back to this in
  [chapter 06](06_fairness_and_reasons.md).

## The split: 70 / 15 / 15

The customers are all from the same months, so there is no "future" to keep away (not like a
match or a booking). A **random** split is right here - with a fixed seed (42) so every run gets
the same customers:

| Part | Customers | Used for |
|---|---|---|
| train | 21,000 | the weights, and the scaling (mean, std) |
| validation | 4,500 | the learning rate, λ, the hidden size, early stopping, **the threshold** |
| test | 4,500 | opened **once**, at the end |

The baseline "everyone pays" is right on 77.4% of the test customers.

## The arrow of the data

Everything in a row is known **before** October: the limit, the statuses and bills of April to
September. DEFAULT is October. If a field were filled after October (for example "sent to a debt
collector"), the model would look wonderful and be useless. Check this for any field you add.

## Words

| Word | Meaning |
|---|---|
| default | not paying the minimum next month |
| credit limit | the most the customer may owe on the card |
| status (PAY_x) | how many months late the payment is |
| class imbalance | one answer is much rarer than the other (22% / 78%) |

## Check yourself

1. Why is "everyone pays" right 77% of the time, and why is it useless?
2. Why is a random split fine here, but not in a project that predicts next year's football?
3. What do you do with EDUCATION = 5? Why not drop those customers?
