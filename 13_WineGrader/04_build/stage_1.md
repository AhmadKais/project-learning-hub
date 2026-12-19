# Stage 1 - The data: read, check, find the copies (2 weeks)

## Before you start

- Read [`00_intro.md`](../01_theory/00_intro.md) and [`01_data_and_honesty.md`](../01_theory/01_data_and_honesty.md)
- Run the first half of [`02_examples/01_data_and_copies.ipynb`](../02_examples/01_data_and_copies.ipynb)
- Exercises `ex01`, `ex02`
- Lesson [`33_databases`](../../lessons/33_databases/LESSON.md) (tables, keys, transactions)

## What you write

| File | Functions |
|---|---|
| `ml/loader.py` | `to_grade`, `check_row`, `read_csv`, `find_duplicates` |
| `data_access/db.py` | `Database.write_many` |
| `data_access/wine_repository.py` | `WineRepository.add_many`, `training_set` |

Step by step: [`06_solve/stage_1.md`](../06_solve/stage_1.md)

## Check

```bash
python -m pytest -v tests/test_loader.py tests/test_wine_db.py
python import_data.py
```

`import_data.py` must say: 6497 wines imported, 0 rows refused, **1177 exact copies marked**.

⚠️ Insert all 6,497 wines in **one** transaction (`write_many`). A commit after every row writes
to the disk 6,497 times - a second becomes minutes.

## For your book

- The two files, the 12 columns, what each one measures (units).
- The map from score to grade and why three grades.
- The copies: how many, why they are a trap for k-NN, and the `dup_of` design.
- The ranges you refuse and why (a broken row is not a strange wine).

## Done when

- [ ] 10 tests green
- [ ] the database has 6,497 wines, 1,177 with `dup_of`
