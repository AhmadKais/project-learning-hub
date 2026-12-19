# Stage 6b - The TLS server and the client (2 weeks)

## Before you start

- Read the second half of [`07_system_security.md`](../01_theory/07_system_security.md) - the protocol and the threats
- Lessons [`31_tcp_framing`](../../lessons/31_tcp_framing/LESSON.md) and
  [`32_threads_locks`](../../lessons/32_threads_locks/LESSON.md)

## What you write

| File | Functions |
|---|---|
| `server/controller.py` | `MatchController.handle`, `predict`, `simulate`, `deploy` |
| `server/match_server.py` | `MatchServer.serve_client` |
| `controllers/match_client.py` | `MatchClient.send` |

Step by step: [`06_solve/stage_6b.md`](../06_solve/stage_6b.md)

## Check

```bash
python -m pytest -v tests/test_server.py
python make_cert.py
python add_user.py dana journalist
python add_user.py admin admin
python run_server.py                 # leave it running
python deploy.py admin               # in a second terminal
```

The tests start a real TLS server on a free port. `test_end_to_end` deploys, predicts, sends a
new result and simulates - all through the socket.

⚠️ The server closes a connection after 10 seconds without a message. The client must then
connect again **once** - that is why `send` has a loop of 2.

## For your book

- The protocol: the commands, one example of each, the error codes.
- The threats table and how each limit answers one threat.
- A sequence diagram of `predict`: client → server → controller → predictor → database → back.
- How you ran it: every step on one computer is in [`07_guide/run_it.md`](../07_guide/run_it.md).
  One computer is enough; on two (optional), use the server's IP in `make_cert.py`, in
  `python run_server.py IP` and in the login screen.

## Done when

- [ ] 53 tests green
- [ ] a prediction from a second terminal, through TLS
