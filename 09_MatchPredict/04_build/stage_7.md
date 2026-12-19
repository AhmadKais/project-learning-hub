# Stage 7 - The windows, the documents, the book (3 weeks)

## Before you start

- Look at the screenshots in [`06_solve/FINISHED.md`](../06_solve/FINISHED.md)
- Read the patterns and layers part of [`07_system_security.md`](../01_theory/07_system_security.md)

## What you write

| File | Functions |
|---|---|
| `controllers/client_controller.py` | `ClientController.login`, `parse_groups` |
| `controllers/train_controller.py` | `TrainController.train` |

The windows (`views/`) are given - read them and change them as you like. They only call the
controllers.

Step by step: [`06_solve/stage_7.md`](../06_solve/stage_7.md)

## Check

```bash
python -m pytest -q                  # all 60
python run_station.py                # machine A: train, watch the curves, deploy
python run_client.py                 # the journalist: predict, tournament, ratings, history
```

⚠️ Training runs in a thread. The thread **never** touches Tkinter - it puts messages on a queue,
and the window reads the queue with `after()`. Tkinter is not thread safe.

## For your book

- Screens of both applications, each with a sentence on what it shows.
- The class diagram by layers, and the five patterns with the class that uses each.
- The test plan: the 60 tests by file, and what each file proves.
- The results chapter: every target from the proposal with the number you got
  (`reports/results.md`).
- What you would do next: Poisson / Dixon-Coles for goals, the Israeli league, K that depends
  on the goal difference, checking the server's predictions on matches that have not been played
  yet.

## Done when

- [ ] 60 tests green
- [ ] both windows work against the server ([`07_guide/run_it.md`](../07_guide/run_it.md) - one computer is enough)
- [ ] the book is submitted
