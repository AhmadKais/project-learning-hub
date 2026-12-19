# Stage 7b - The server, the client, the lab windows (2 weeks)

## Before you start

- Read the protocol and security parts of [`08_two_machines_security.md`](../01_theory/08_two_machines_security.md)
- Lessons [`31_tcp_framing`](../../lessons/31_tcp_framing/LESSON.md) · [`32_threads_locks`](../../lessons/32_threads_locks/LESSON.md)

## What you write

| File | Functions |
|---|---|
| `server/controller.py` | `ServerController.handle`, `deploy` |
| `server/grade_server.py` | `GradeServer.serve_client` |
| `controllers/grade_client.py` | `GradeClient.send` |
| `controllers/app_controller.py` | `AppController.parse` |
| `views/classify_view.py` | `ClassifyView.show` |

## Check

```bash
python -m pytest -v tests/test_server.py tests/test_controllers_layers.py
```

Then the real thing, on one computer or two:

```bash
python make_cert.py [server-ip]          # once
python add_key.py seif lab               # machine B - write the key down
python add_key.py admin admin
python run_server.py                     # machine B
python deploy.py [server-ip]   # machine A, asks for the admin key (never type a key on the command line)
python run_client.py                     # the lab
python approve_wines.py fetch  # machine A: wines added in the lab (asks for the key)
python approve_wines.py list
python approve_wines.py approve 6498
```

Every step on one computer, with the real output: [`07_guide/run_it.md`](../07_guide/run_it.md).

Optional, on two computers: run `make_cert.py` with the server's IP, copy `cert.pem` (not `key.pem`!) to
the other computer, and put the training station's IP in `DEPLOY_FROM`.

## For your book

- The protocol table and one example of each message.
- One thread per client, the semaphore of 20, the rate limit, the line limit, the timeout.
- Deploy: a new folder, checked, then swapped under a lock - an answer never sees half a model.
- Poisoning: a wine from the lab waits, is flagged when its neighbours disagree, trains only
  after approval.
- Screenshots of the four tabs; the round-trip time (about 1.4 ms).

## Done when

- [ ] 78 tests green (stages 1-7b)
- [ ] the client grades a wine through the server ([`07_guide/run_it.md`](../07_guide/run_it.md) - one computer is enough)
