# Stage 6a - The bundle, the predictor, the database and the login (1 week)

## Before you start

- Read the first half of [`07_system_security.md`](../01_theory/07_system_security.md)
- Lesson [`33_databases`](../../lessons/33_databases/LESSON.md)

## What you write

| File | Functions |
|---|---|
| `ml/bundle.py` | `save_bundle`, `load_bundle` |
| `ml/predictor.py` | `Predictor.probabilities`, `add_result` |
| `data_access/repositories.py` | `RatingRepository.top`, `UserRepository.fails_since` |
| `server/auth.py` | `hash_password`, `Auth.login`, `Auth.who` |

Step by step: [`06_solve/stage_6a.md`](../06_solve/stage_6a.md)

## Check

```bash
python -m pytest -v tests/test_bundle_predictor.py tests/test_repositories_auth.py
python train.py           # writes bundles/current
```

`test_bundle_hash` changes one number in `model.json` - your `load_bundle` must refuse it.
`test_login_lock_and_token_expiry` uses a fake clock: 5 wrong tries lock the account, 16
minutes later it opens, and a token dies after 60 minutes.

## For your book

- The bundle: the two files, sha256, why JSON and not pickle.
- The six tables (with the CHECKs, the CASCADE and the index), and the top-10 query.
- Passwords: salt, scrypt, `compare_digest`, the dummy hash, the lock, the tokens.

## Done when

- [ ] 45 tests green
- [ ] `bundles/current/model.json` and `meta.json` exist
