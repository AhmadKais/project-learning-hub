# Stage 6b - The TLS server and the client (2 weeks)

## Before you start

- Read the protocol part of [`07_server_privacy_security.md`](../01_theory/07_server_privacy_security.md)
- Lessons [`31_tcp_framing`](../../lessons/31_tcp_framing/LESSON.md) ·
  [`32_threads_locks`](../../lessons/32_threads_locks/LESSON.md)

## What you write

| File | Functions |
|---|---|
| `server/controller.py` | `IdController.handle`, `identify`, `deploy` |
| `server/id_server.py` | `IdServer.serve_client` |
| `controllers/id_client.py` | `IdClient.send` |

Step by step: [`06_solve/stage_6b.md`](../06_solve/stage_6b.md)

## Check

```bash
python -m pytest -v tests/test_server.py
```

## Run it - one computer is enough

```bash
python make_cert.py                 # once - needs openssl (on Windows it comes with Git)
python add_user.py ana operator     # the entry station's user (asks for the password)
python add_user.py admin admin      # who may deploy
python run_server.py                # terminal 1: "model: none - deploy one"
python deploy.py admin              # terminal 2: asks for the password
python run_camera.py                # terminal 2 (or 3): log in as ana
```

Without a deploy the server answers `no_model` - the serial link of the proposal. Every step with
the real output: [`07_guide/run_it.md`](../07_guide/run_it.md).

Optional, on two computers: `python make_cert.py <B's ip>` and `python run_server.py <B's ip>` on
the server, copy `cert.pem` (never `key.pem`) to the others, `python deploy.py admin <B's ip>`,
and open port 5080 in the server's firewall.

## For your book

- The protocol table and one real request and answer.
- The table of attacks and defences, each with its test.

## Done when

- [ ] 64 tests green (stages 1-6b)
- [ ] the entry station identifies a sample photo through the server ([`07_guide/run_it.md`](../07_guide/run_it.md) - one computer is enough)
