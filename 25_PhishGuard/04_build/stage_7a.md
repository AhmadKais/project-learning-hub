# Stage 7a - The database (1 week)

## Before you start

- Read the database part of [`07_server_security.md`](../01_theory/07_server_security.md)
- Lesson [`33_databases`](../../lessons/33_databases/LESSON.md)
- Open `phishguard/data/schema.sql` and draw the 5 tables (ERD) for the book

## What you write

| File | Functions |
|---|---|
| `phishguard/data/repositories.py` | `ScanRepository.add`, `history`, `set_feedback`, `wrong_features`, `DatasetRepository.leaking_domains` |

Step by step: [`06_solve/stage_7a.md`](../06_solve/stage_7a.md)

## Check

```bash
python -m pytest -v tests/test_repositories.py
```

## For your book

- The ERD, and why `threshold` is saved in every scan and `contribution` in `features_log`.
- The four queries of the proposal (sanity, wrong features, model comparison, daily usage) and
  their real output.
- `test_sql_injection_is_only_text`.

## Done when

- [ ] 47 tests green (stages 1-7a)
