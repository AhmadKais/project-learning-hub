# Every feature - what it does, how to use it, where it lives

For each feature: what the user does, what happens inside, the code, and the test that checks
it. Screenshots: [`06_solve/FINISHED.md`](../06_solve/FINISHED.md). How to start every program:
[`run_it.md`](run_it.md).

## The programs

| Program | Who uses it | Start it with |
|---|---|---|
| training station (machine A) | the data person | `python run_station.py` (or `python train.py`) |
| reports (machine A) | the data person, for the book | `python analyse.py`, `python evaluate.py` |
| server (machine B) | nobody - it waits for clients | `python run_server.py` |
| new results (the admin) | after a real match | `python add_result.py ...` |
| journalist's app | sports journalists | `python run_client.py` |

On one computer, run them in separate terminals.

---

## Training station

### Train tab

| Control | What it does | Inside | Code |
|---|---|---|---|
| K | how far one match moves the ratings (20-80) | `EloRater(k=...)` | `ml/elo.py` |
| H (home) | the home team's bonus in rating points; 0 on neutral ground | `EloRater.diff` | `ml/elo.py` |
| learning rate | the softmax's step size | `SoftmaxGD(lr=...)` | `ml/softmax.py` |
| K kind | "same K", or "K by importance": a World Cup match counts 1.5 x, a friendly 0.5 x | `EloRater.k_of`, `config.IMPORTANCE` | `ml/elo.py` |
| **Train** | Elo over all 50,093 matches in time order, then the softmax on 1995-2015 with early stopping on 2016-2019; the loss curves grow live; the button is disabled meanwhile | `TrainController.start` -> `train_model`; `LiveChart` -> queue -> `TrainTab.poll` | `controllers/train_controller.py`, `ml/pipeline.py`, `views/train_tab.py` |
| the result | the validation log loss, the best epoch and today's top 10 | `train` puts ("done", ...) on the queue | the same |
| bundle | written to `bundles/current` after every training: every rating, W, b, K, H, and `meta.json` with the sha256 | `save_bundle` | `ml/bundle.py` |
| **Deploy to machine B** | server, admin name, password -> sends the bundle; the status shows the version the server now runs | `TrainController.deploy` -> `MatchClient.deploy` | `controllers/` |

Numbers are checked before training: "K, H and the learning rate must be numbers", "K and lr
must be above 0, H 0 or more".

### Ratings over time tab
Type teams split by commas -> **Show**: every team's rating since 1990, from the training
database (written after every training). A name it does not know is named in the status bar.
Code: `Station.show_ratings`, `RatingRepository.history`.

### Runs tab
Every training: K, H, K kind, lr, validation log loss, the time. Every epoch is saved too
(table `epochs`). Code: `Station.show_runs`, `RunRepository`.

Tests: `test_matches.py`, `test_elo.py` (the hand example, no future in the features, the
update is a gradient step), `test_softmax.py` (the gradient check), `test_models_evaluator.py`,
`test_controllers_layers.py` (`test_train_controller_end_to_end`).

## The reports (for the book)

| Script | What it finds | Output |
|---|---|---|
| `analyse.py` | 50,093 matches, 335 teams; home win / draw / away by match kind and ground; the goal differences; the matches per year; teams with few matches | `reports/analysis.md`, 2 pictures |
| `evaluate.py` | the grid of 40 Elo settings and the learning rates on validation; the two baselines and our model on the test years **once** (log loss 0.8726, accuracy 60.4%); calibration; the scores by continent and match kind; today's top 10 and the ratings over time; World Cup 2022 with the ratings from the day before (Argentina 24.0%); the time of one prediction | `reports/results.md`, 4 pictures |

---

## Command-line tools

| Command | What it does |
|---|---|
| `python train.py [K] [H]` | trains with that K and H, writes the run, the ratings and the bundle |
| `python make_cert.py [ip]` | the server's certificate and key, once |
| `python add_user.py NAME [journalist\|admin]` | a user; the password is typed twice, never on the command line |
| `python deploy.py ADMIN [ip]` | sends `bundles/current` to the running server |
| `python add_result.py ADMIN HOME AWAY HG AG [neutral]` | a real result: the server's ratings learn from it and keep it |

---

## Server

One JSON line in, one JSON line out, over TLS. After `login` the client gets a **token**
(valid 60 minutes) and sends it with every message, so a new connection does not need the
password again.

| Request (`cmd`) | Who | What it does |
|---|---|---|
| `login` | anyone | scrypt check, lock after 5 failed tries in 15 minutes; returns the token and the role |
| `predict` | journalist | home, away, neutral -> the three chances, both ratings and the version; saved in the user's history |
| `simulate` | journalist | 2, 4, 8 or 16 groups of 4, up to 50,000 runs -> every team's chance to win, and the seconds |
| `ratings` | journalist | the top 400 teams |
| `history` | journalist | my last 50 predictions, with the result once it is known |
| `model` | journalist | the version, K, H, how many teams, the results |
| `result` | admin | a real result: one Elo update, saved in the bundle; the waiting predictions get the result |
| `deploy` | admin | checks a new bundle in a new folder (sha256, every key, W 2 x 3) and swaps it under a lock; a broken bundle is refused and the old model stays |

Errors are `{"ok": false, "error": CODE, "message": TEXT}`:

| Code | When |
|---|---|
| `bad_request` | not JSON, an unknown command |
| `unauthorized` | not logged in, an old token, a wrong password, locked, an admin command from a journalist |
| `bad_field` | a field missing or of the wrong type, an unknown team, a team against itself, bad groups, too many runs, goals outside 0..50, a broken bundle |
| `no_model` | nothing deployed yet |
| `too_large` | a line over 8 KB (an admin's deploy may be 2 MB) |
| `slow_down` | more than 20 messages in one second |
| `busy` | 20 clients are already connected |

Security, layer by layer: TLS (the client checks the certificate); scrypt with a salt, a lock
and a dummy check for unknown names; tokens that expire; a role per command; every field
checked; SQL only with `?`; 8 KB lines, 20 messages a second, 50,000 runs at most, 10 s timeout,
20 clients; deploy checked before it replaces anything; JSON bundles, never pickle. Code:
`server/`. Tests: `test_repositories_auth.py`, `test_bundle_predictor.py`, `test_server.py`.

---

## Journalist's app

| Screen / control | What it does | Inside |
|---|---|---|
| Log in | server, user name, password (Enter logs in); wrong -> the reason in the status bar | `ClientApp.connect` -> `ClientController.login` |
| **Predict a match** tab | home team, away team (lists of every team), neutral ground, **Predict** -> both ratings and three bars | `PredictTab.predict` -> `cmd: predict` -> `Predictor.predict` |
| **Tournament** tab | groups (one line each, 4 teams split by commas), runs, **Simulate** -> every team's chance to win | `TournamentTab.simulate` -> `ClientController.parse_groups` -> `cmd: simulate` -> `TournamentSimulator.run` |
| World Cup 2022 groups | fills the 8 real groups | `TournamentTab.sample` |
| **Ratings** tab | every team, best first (loads when you open it) | `ClientApp.refresh` -> `cmd: ratings` |
| **My predictions** tab | my last 50, with the result once the admin sent it | `ClientApp.refresh` -> `cmd: history` |
| the status bar | who is logged in, the model, K and H, and every message | `ClientApp.status` |
| the yellow line | "not for betting" - never goes away | `NOTICE` |
| after 60 minutes | the login is old; the window goes back to the login form | `ClientController.message`, `ClientApp.status` |
| after a quiet minute | the server closed the quiet connection; the next click opens a new one by itself | `MatchClient.send` |

Tests: `test_controllers_layers.py` (the client controller with a fake client, the windows
never import `socket` or `sqlite3`, `ml/` never imports the windows), `test_server.py` (the
whole flow end to end), `test_simulator.py`.

---

## The databases

| File | Table | One row per | Written by |
|---|---|---|---|
| `matchpredict_training.db` | `runs` | training: K, H, K kind, lr, validation loss | the station, `train.py` |
| | `epochs` | epoch of a run | the same |
| | `ratings` | team and match since 1990: the rating after it (about 66,000 rows) | the same, after every training |
| `matchpredict_server.db` | `predictions` | prediction: who, the match, the chances, the version, the result | `predict`; `result` fills it |
| | `users` | user: name, salt, scrypt hash, role | `add_user.py` |
| | `login_attempts` | login try: name, ok or not, time | `login` |

Look inside with "DB Browser for SQLite", or:

```bash
python -c "import sqlite3; print(sqlite3.connect('matchpredict_server.db').execute('select username, match, result from predictions').fetchall())"
```
