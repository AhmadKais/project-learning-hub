# Stage 7a - The database and the app logic (1 week)

## Before you start

- Read [`07_server_security.md`](../01_theory/07_server_security.md) (the database and MVP parts)
- Lesson [`33_databases`](../../lessons/33_databases/LESSON.md)
- Open `data_access/schema.sql` and draw the 5 tables and their links (ERD) for the book

## What you write

| File | Functions |
|---|---|
| `data_access/scan_repo.py` | `ScanRepository.add`, `history` |
| `data_access/feedback_repo.py` | `FeedbackRepository.pending`, `error_rate_last_week` |
| `presenter/presenter.py` | `Presenter.on_check`, `on_feedback` |

Step by step: [`06_solve/stage_7a.md`](../06_solve/stage_7a.md)

## Check

```bash
python -m pytest -v tests/test_repositories.py tests/test_presenter.py
```

`test_presenter.py` uses a **fake view**: an object that only writes down what the presenter
asked it to show. This is the point of MVP - all the logic is tested without a window.

## For your book

- The ERD and why `scans` keeps only 500 characters.
- `test_sql_injection_is_just_text` - what it shows.
- MVP: who talks to whom (view -> presenter -> client -> server), with a sequence diagram of
  "Check".

## Done when

- [ ] 48 tests green (stages 1-7a)
