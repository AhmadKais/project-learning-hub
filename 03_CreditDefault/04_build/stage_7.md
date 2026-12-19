# Stage 7 - The windows, the documents, the book (2 weeks)

## Before you start

- Look at the screenshots in [`06_solve/FINISHED.md`](../06_solve/FINISHED.md)
- Read the patterns and layers part of [`07_system_security.md`](../01_theory/07_system_security.md)

## What you write

| File | Functions |
|---|---|
| `controllers/desk_controller.py` | `DeskController.to_customer`, `export` |
| `controllers/train_controller.py` | `TrainController.train` |

The windows (`views/`) are given - read them and change them as you like. They only call the
controllers.

Step by step: [`06_solve/stage_7.md`](../06_solve/stage_7.md)

## Check

```bash
python -m pytest -q                  # all 55
python run_station.py                # machine A: train both, watch the curves, ROC and cost, deploy
python run_client.py                 # the agent: risk list, "I called", export, score a customer
```

⚠️ Training runs in a thread. The thread **never** touches Tkinter - it puts messages on a queue,
and the window reads the queue with `after()`. Tkinter is not thread safe.

## For your book

- Screens of both applications, each with a sentence on what it shows.
- The class diagram by layers, and the five patterns with the class that uses each.
- The test plan: the 55 tests by file, and the seven tests of the proposal by name.
- The results chapter: every target from the proposal with the number you got.
- What you would do next: a model that is easier to explain AND strong (a small tree ensemble with
  reasons), the reasons from the network itself, checking the model again every month for drift,
  a "do not call before" date after a call.

## Done when

- [ ] 55 tests green
- [ ] both windows work against the server ([`07_guide/run_it.md`](../07_guide/run_it.md) - one computer is enough)
- [ ] the book is submitted
