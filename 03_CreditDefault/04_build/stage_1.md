# Stage 1 - The data: read, check, analyse (2 weeks)

## Before you start

- Read [`00_intro.md`](../01_theory/00_intro.md) and [`01_data.md`](../01_theory/01_data.md)
- Run the first half of [`02_examples/01_data_and_features.ipynb`](../02_examples/01_data_and_features.ipynb)
- Exercises `ex01`-`ex03`
- Lessons [`01_what_is_learning`](../../lessons/01_what_is_learning/LESSON.md),
  [`05_cross_validation_leakage`](../../lessons/05_cross_validation_leakage/LESSON.md)

## What you write

| File | Functions |
|---|---|
| `ml/loader.py` | `check_customer`, `clean_codes`, `read_customers` |

Step by step: [`06_solve/stage_1.md`](../06_solve/stage_1.md)

## Check

```bash
python -m pytest -v tests/test_loader.py
python analyse.py            # reports/analysis.md + reports/bill_log.png
```

`test_bad_rows_are_reported` puts age 150 on line 3 and a letter on line 4: both must be in the
errors with their line numbers, and the other rows must still be read.

## For your book

- The dataset: where from, the licence, the 23 fields, what PAY_x = -2, -1, 0, 1..9 mean.
- The undocumented codes and what you did with them.
- The analysis: the default rate (22.1%), "everyone pays" (77.9%), the rate by PAY_0, by
  education, by age and sex, the growing delays (32.6% against 17.8%), the negative bills.
- Why accuracy is not the main measure here.

## Done when

- [ ] 6 tests green
- [ ] `reports/analysis.md` exists and you can explain every number in it
