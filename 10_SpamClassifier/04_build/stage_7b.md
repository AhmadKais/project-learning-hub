# Stage 7b - The TLS server and the app (2 weeks)

## Before you start

- Read [`07_server_security.md`](../01_theory/07_server_security.md) again (protocol and limits)
- Lessons [`31_tcp_framing`](../../lessons/31_tcp_framing/LESSON.md) ·
  [`32_threads_locks`](../../lessons/32_threads_locks/LESSON.md)

## What you write

| File | Functions |
|---|---|
| `server/protocol.py` | `Commands.check_key`, `handle`, `classify`, `deploy` |
| `server/socket_server.py` | `SocketServer.serve_client` |
| `presenter/scan_client.py` | `ScanClient.send` |

Step by step: [`06_solve/stage_7b.md`](../06_solve/stage_7b.md)

## Check

```bash
python -m pytest -v tests/test_server.py tests/test_layers.py
python -m pytest -q                         # everything: 57 passed
```

## Run it on one machine

```bash
python server/make_cert.py      # once (needs openssl; on Windows it comes with Git)
python add_key.py dana client   # prints a key ONCE - copy it
python add_key.py boss admin    # the admin key, for the Retrain tab and deploy.py
python run_server.py            # terminal 1
python run_app.py               # terminal 2 - type the key
```

Every step on one computer, with the real output: [`07_guide/run_it.md`](../07_guide/run_it.md).

## Two computers (optional)

One computer is enough. To show it on two:

On machine B (the server), with its IP, for example 192.168.1.20:

```bash
python server/make_cert.py 192.168.1.20
python run_server.py 192.168.1.20
```

Copy `server/cert.pem` (never key.pem) to machine A into the same folder, then
`python run_app.py 192.168.1.20`. Open port 5060 in the Windows firewall of machine B.
The keys are made on machine B with `add_key.py`; there is no key in `config.yaml` or in the
code, so the public repository never holds a working key.

## For your book

- The protocol table and one real request and reply.
- The table of attacks and defences, each with the test that checks it.
- Screenshots of the three tabs (see [`06_solve/FINISHED.md`](../06_solve/FINISHED.md)).
- The retrain loop: feedback -> retrain -> compare -> deploy, with real numbers.

## Done when

- [ ] 57 tests green
- [ ] the app works through the server ([`07_guide/run_it.md`](../07_guide/run_it.md) - one computer is enough)
