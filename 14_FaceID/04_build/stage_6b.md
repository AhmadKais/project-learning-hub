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

## Run it on two machines

```bash
# machine B (the server)
python make_cert.py <B's ip>                    # needs openssl (on Windows it comes with Git)
python add_user.py ryan operator    # the entry station's user (asks for the password)
python add_user.py admin admin      # who may deploy
python run_server.py <B's ip>                   # "model: none - deploy one"

# machine A (training): copy cert.pem from B (never key.pem)
python deploy.py admin <B's ip>      # asks for the password

# any computer with cert.pem
python run_camera.py
```

Open port 5080 in the firewall of machine B. Without a deploy, B answers `no_model` - the serial
link of the proposal.

## For your book

- The protocol table and one real request and answer.
- The table of attacks and defences, each with its test.

## Done when

- [ ] 62 tests green (stages 1-6b)
