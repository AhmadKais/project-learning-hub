# Stage 7b - The server, the client and the screens (2 weeks)

## Before you start

- Read [`07_server_security.md`](../01_theory/07_server_security.md) again
- Lessons [`31_tcp_framing`](../../lessons/31_tcp_framing/LESSON.md) ·
  [`32_threads_locks`](../../lessons/32_threads_locks/LESSON.md)

## What you write

| File | Functions |
|---|---|
| `phishguard/server/commands.py` | `Commands.check_key`, `handle`, `scan`, `deploy` |
| `phishguard/server/socket_server.py` | `SocketServer.serve_client` |
| `phishguard/controllers/scan_client.py` | `ScanClient.send` |
| `phishguard/controllers/app_controller.py` | `AppController.scan`, `feedback` |

The three screens (`phishguard/views/`) are written - they only show things and call the
controller. Read them.

Step by step: [`06_solve/stage_7b.md`](../06_solve/stage_7b.md)

## Check

```bash
python -m pytest -v tests/test_server.py tests/test_controller.py tests/test_security.py
python -m pytest -q                       # everything: 60 passed
```

## Run it

```bash
python make_cert.py             # once (needs openssl; on Windows it comes with Git)
python add_key.py liraz client  # prints a key ONCE - copy it
python add_key.py boss admin    # the admin key, for deploy.py
python run_server.py            # terminal 1 (machine B)
python run_app.py               # terminal 2 - type the key
```

Every step on one computer, with the real output: [`07_guide/run_it.md`](../07_guide/run_it.md).

Two computers (optional - one is enough): on machine B `python make_cert.py <its-ip>` and `python run_server.py <its-ip>`;
copy `cert.pem` (never key.pem) to machine A and run `python run_app.py <server-ip>`. Open
port 5070 in the firewall of machine B. Put machine A's address in `DEPLOY_FROM` in `config.py` on
machine B: a deploy from any other address is refused, as the proposal says. The keys are made
with `add_key.py` - no key is in the code, so the public repository never holds a working key.
`python deploy.py <server-ip>` sends a new model.

## For your book

- The protocol table and one real request and reply.
- The table of attacks and defences, each with its test.
- Screenshots of the three screens (see [`06_solve/FINISHED.md`](../06_solve/FINISHED.md)).

## Done when

- [ ] 60 tests green
- [ ] the app works through the server ([`07_guide/run_it.md`](../07_guide/run_it.md) - one computer is enough)
