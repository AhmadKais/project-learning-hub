# Stage 1 - The data: read, check, merge, split by years (2 weeks)

## Before you start

- Read [`00_intro.md`](../01_theory/00_intro.md) and [`01_data_and_time.md`](../01_theory/01_data_and_time.md)
- Run [`02_examples/01_data_and_time.ipynb`](../02_examples/01_data_and_time.ipynb) - the last cell shows the time trap
- Exercises `ex01`-`ex03`
- Lesson [`01_what_is_learning`](../../lessons/01_what_is_learning/LESSON.md) and
  [`05_cross_validation_leakage`](../../lessons/05_cross_validation_leakage/LESSON.md)

## What you write

| File | Functions |
|---|---|
| `ml/matches.py` | `Match.outcome`, `load_matches`, `kind`, `continents`, `split_years` |

Step by step: [`06_solve/stage_1.md`](../06_solve/stage_1.md)

## Check

```bash
python -m pytest -v tests/test_matches.py
python analyse.py
```

`analyse.py` must say: 50,093 matches, 0 bad rows, 335 teams; train 19,334, validation 3,935,
test 6,717.

## For your book

- The dataset: who made it, the licence (CC0), the columns, what `neutral` means.
- The renames table and the choices the dataset already made (West Germany = Germany).
- The table of results by kind and ground (`reports/analysis.md`): home advantage, more draws in
  friendlies.
- Why the split is by years, and why Elo starts in 1872 but the model in 1995.

## Done when

- [ ] 6 tests green
- [ ] `reports/analysis.md` and the two figures exist and you can explain every number
