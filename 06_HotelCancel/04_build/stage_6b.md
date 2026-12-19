# Stage 6b - The server on machine B and the reception client (2 weeks)

## Before you start

- Read the rest of [`07_server_security.md`](../01_theory/07_server_security.md)
- Lessons [`31_tcp_framing`](../../lessons/31_tcp_framing/LESSON.md) ·
  [`32_threads_locks`](../../lessons/32_threads_locks/LESSON.md)

## What you write

| File | Functions |
|---|---|
| `server/fields.py` | `check_booking` |
| `server/controller.py` | `error`, `deploy`, `handle`, `login`, `booking`, `date` |
| `server/server.py` | `read_line`, `answer`, `client` |
| `controllers/reservations_controller.py` | `send` |

The screens (`views/`), `train_controller.py`, `make_cert.py` and the `run_*.py` scripts are
ready - read them and change the look if you like.

Step by step: [`06_solve/stage_6b.md`](../06_solve/stage_6b.md)

## Check

```bash
python -m pytest -q            # everything green (50)
```

## The certificate

`python server/make_cert.py` runs the `openssl` program. Linux and macOS have it. On Windows it
comes with Git: if the script says "openssl not found", add `C:\Program Files\Git\usr\bin` to
PATH, or run the script from "Git Bash".

## Run it

On one computer - three terminals - step by step: [`07_guide/run_it.md`](../07_guide/run_it.md).
One computer is enough. If you want to show it on two computers:

| Machine A (training) | Machine B (server) | Reception |
|---|---|---|
| `python run_trainer.py` -> Train -> Export bundle | `python server/make_cert.py <B's IP>` | copy `server/cert.pem` from B |
| `scp -r bundles/v1 user@B:project/bundles/` | `python add_user.py dana reception` | `python run_client.py <B's IP>` |
| | `python run_server.py bundles/v1 0.0.0.0` | log in, score, open a date |

On one computer use 127.0.0.1 everywhere. Windows firewall: allow Python on port 5050 the first
time it asks. Screenshots: [`06_solve/FINISHED.md`](../06_solve/FINISHED.md).

## Security checks to show the examiner

- Send `reservation_status` in a booking -> `invalid_field` (the leak cannot come back).
- Send a 9 KB line -> `too_large`.
- Connect without TLS (plain socket) -> no answer.
- Log in as a reception user and send `deploy` -> `unauthorized`.
- As admin, send `deploy` with `../v1` or a full path -> `invalid_field`: only a folder name inside
  `bundles/` is accepted, so nobody can make the server read files from other places.

## Done when

- [ ] all tests green
- [ ] the full flow works: train, export, server, reception, deploy ([`07_guide/run_it.md`](../07_guide/run_it.md))
