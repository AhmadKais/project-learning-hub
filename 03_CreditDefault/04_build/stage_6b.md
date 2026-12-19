# Stage 6b - The TLS server and the client (2 weeks)

## Before you start

- Read the second half of [`07_system_security.md`](../01_theory/07_system_security.md)
- Lessons [`31_tcp_framing`](../../lessons/31_tcp_framing/LESSON.md),
  [`32_threads_locks`](../../lessons/32_threads_locks/LESSON.md)

## What you write

| File | Functions |
|---|---|
| `server/controller.py` | `CreditController.handle`, `score`, `contacted`, `deploy` |
| `server/credit_server.py` | `CreditServer.serve_client` |
| `controllers/credit_client.py` | `CreditClient.send` |

Step by step: [`06_solve/stage_6b.md`](../06_solve/stage_6b.md)

## Check

```bash
python -m pytest -v tests/test_server.py
python make_cert.py                  # once: cert.pem + key.pem
python add_user.py dana agent        # machine B
python add_user.py boss manager
python run_server.py                 # machine B
python deploy.py boss                # machine A -> B
python make_month_file.py            # the month's customers, without the answer
python score_month.py                # machine B: score them -> the risk list
```

`test_end_to_end` is the proposal's system test: deploy, score two customers, the risk list,
"I called" (a second agent cannot change it), export (logged). `test_server_input` sends age 150,
a missing field, a name instead of a C-number and a 9 KB line - an error each time, never a crash.

Every step on one computer, with the real output: [`07_guide/run_it.md`](../07_guide/run_it.md). One computer is
enough. On two computers (optional): copy `cert.pem` (never `key.pem`) to the client, and set `HOST` in `config.py`
to the server's address.

## For your book

- The protocol: the commands, an example of each, the error codes.
- The threats table, layer by layer.
- A sequence diagram of one `score` request: client → TLS → server → controller → service →
  repository → answer.
- The timings: one score in the service and through the server, a month of 4,500 customers.

## Done when

- [ ] 49 tests green
- [ ] the client on one computer gets risks from the server on another
- [ ] milestone of the proposal (end of week 14): server, login, hash
