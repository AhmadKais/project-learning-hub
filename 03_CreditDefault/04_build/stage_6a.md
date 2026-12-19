# Stage 6a - The bundle, the scoring service, the database and the login (1 week)

## Before you start

- Read the first half of [`07_system_security.md`](../01_theory/07_system_security.md)
- Lesson [`33_databases`](../../lessons/33_databases/LESSON.md)

## What you write

| File | Functions |
|---|---|
| `ml/bundle.py` | `save_bundle`, `load_bundle` |
| `ml/scorer.py` | `ScoringService.check`, `score` |
| `data_access/repositories.py` | `ScoreRepository.risk_list`, `mark_contacted` |
| `server/auth.py` | `Auth.login`, `Auth.who` |

Step by step: [`06_solve/stage_6a.md`](../06_solve/stage_6a.md)

## Check

```bash
python -m pytest -v tests/test_bundle_scorer.py tests/test_repositories_auth.py
python train.py           # writes bundles/current
```

`test_bundle_hash` changes one number in `model.json` - your `load_bundle` must refuse it.
`test_server_input` (the scorer part) sends a missing field, age 7, a number as text and `True`:
each must raise `BadCustomer` with the right field name. `test_login_lock_and_token_expiry` uses a
fake clock: 5 wrong tries lock the account, 16 minutes later it opens, a token dies after 60 minutes.

## For your book

- The bundle: the two files, sha256, the checks, why JSON and not pickle, why the threshold is in it.
- The six tables (with the CHECKs, the CASCADE and the index), the top-10% query, and the upsert
  that keeps "called by".
- Personal data: only C-numbers, every export logged.
- Passwords: bcrypt, the dummy hash, the lock, the tokens.

## Done when

- [ ] 41 tests green
- [ ] `bundles/current/model.json` and `meta.json` exist
