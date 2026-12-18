# Stage 1 - The messages and a fair split (2 weeks)

## Before you start

- Read [`00_intro.md`](../01_theory/00_intro.md) and [`01_data_and_split.md`](../01_theory/01_data_and_split.md)
- Run [`02_examples/01_data_and_words.ipynb`](../02_examples/01_data_and_words.ipynb)
- Exercises `ex01` - `ex02`
- Lessons [`00_math_toolkit`](../../lessons/00_math_toolkit/LESSON.md) ·
  [`05_cross_validation_leakage`](../../lessons/05_cross_validation_leakage/LESSON.md)

## What you write

| File | Functions |
|---|---|
| `model/data.py` | `load_messages`, `stratified_split`, `overlap` |

Step by step: [`06_solve/stage_1.md`](../06_solve/stage_1.md)

## Check

```bash
python -m pytest -v tests/test_data.py
```

## For your book

- The dataset: source (UCI SMS Spam Collection, CC BY 4.0), 5,574 lines, 403 duplicates,
  5,171 left, 653 spam (12.6%).
- Why duplicates are removed (leakage) and why the split is stratified.
- The table of the three parts: 3,619 / 776 / 776, each 12.6% spam.

## Done when

- [ ] 3 tests green
- [ ] you can explain why "always ham" gets 87% accuracy and why that number is useless
