# Stage 6a - The model bundle, the database, passwords (1 week)

## Before you start

- Read the security part of [`07_server_privacy_security.md`](../01_theory/07_server_privacy_security.md)
- Lesson [`33_databases`](../../lessons/33_databases/LESSON.md)
- Open `data_access/schema.sql` and draw the ERD for the book

## What you write

| File | Functions |
|---|---|
| `ml/bundle.py` | `Bundle.save`, `Bundle.load` |
| `data_access/repositories.py` | `RunRepository.compare_k`, `RequestRepository.add`, `results_by_day` |
| `server/auth.py` | `hash_password`, `check_password` |

Step by step: [`06_solve/stage_6a.md`](../06_solve/stage_6a.md)

## Check

```bash
python -m pytest -v tests/test_bundle.py tests/test_repositories.py
```

## For your book

- The bundle files and meta.json with the sha256 of each - and the demo: change t_prob to 0 in
  thresholds.json ("accept everybody") and see it refused.
- Why never pickle.
- The ERD; the CHECK on consent; requests without an image column; the compare-k query.

## Done when

- [ ] 54 tests green (stages 1-6a)
