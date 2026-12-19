# Stage 6a - The checked bundle, the database and the passwords (1 week)

First half of the proposal's stage 6 ("server, manager panel, hash", 3 weeks).

## Before you start

- Read the parts "Passwords", "The bundle" and "SQL with parameters" of
  [`07_server_security.md`](../01_theory/07_server_security.md)
- Lesson [`33_databases`](../../lessons/33_databases/LESSON.md)
- Open `data_access/schema.sql` and draw the 4 tables on paper

## What you write

| File | Functions |
|---|---|
| `ml/bundle.py` | `Bundle.sha256`, `save`, `load` |
| `data_access/repositories.py` | the 9 methods of `UserRepository`, `BookingRepository`, `RunRepository` |
| `server/auth.py` | `hash_password`, `Auth.login` |

Step by step: [`06_solve/stage_6a.md`](../06_solve/stage_6a.md)

## Check

```bash
python -m pytest -v tests/test_bundle.py tests/test_repositories.py tests/test_auth.py
python train.py mlp            # now it also saves bundles/v1 and the run
python add_user.py dana reception
```

Open `hotelcancel.db` with "DB Browser for SQLite": the run and its epochs are there, and the
password is a `$2b$...` hash, not the password.

## Security checks to show the examiner

- Change one byte of `bundles/v1/model.npz` (a hex editor, or Python) -> `Bundle.load` refuses it.
- 5 wrong passwords -> the account is locked for 15 minutes (`tests/test_auth.py` shows it with
  a fake clock, so you do not wait 15 minutes).

## Done when

- [ ] 35 tests green (stages 1-6a)
- [ ] you can explain why the bundle is not a pickle file
