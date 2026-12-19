# Every feature - what it does, how to use it, where it lives

For each feature: what the user does, what happens inside, the code, and the test that checks
it. Screenshots: [`06_solve/FINISHED.md`](../06_solve/FINISHED.md). How to start every program:
[`run_it.md`](run_it.md).

## The three programs

| Program | Who uses it | Start it with |
|---|---|---|
| training station (machine A) | the data person | `python run_trainer.py` (or `python train.py mlp`) |
| server (machine B) | nobody - it waits for clients | `python run_server.py bundles/v1` |
| reception | the hotel's reception | `python run_client.py` |

On one computer, run them in three terminals.

---

## Training station

| Control | What it does | Inside | Code |
|---|---|---|---|
| model | `mlp` (a network with one hidden layer) or `logistic` | `make_model(kind, ...)` | `ml/models.py` |
| hidden neurons | size of the hidden layer (mlp only) | `MLP(hidden=...)` | `ml/models.py` |
| learning rate | how big each gradient step is | `Trainer(lr=...)`, `Model.step` | `ml/trainer.py` |
| max epochs | the most passes over the training bookings; early stopping usually ends sooner | `EarlyStopping(patience=8)` | `ml/callbacks.py` |
| empty room (€) / guest without room (€) | the two costs of a wrong answer, used to choose the threshold | `best_threshold(..., room_price, compensation)` | `ml/evaluator.py` |
| **Leak check** | lists the 10 columns that guess the answer best **alone**. `reservation_status` scores 1.000: it *is* the answer, written after the guest came or cancelled. Above 0.98 is marked "<-- leak!" | `LeakCheck.scores` on the training months | `ml/leak_check.py` |
| **Random vs time split** | trains the same logistic model on a random split and on the split by time. The random split looks better (AUC 0.898 vs 0.863) because it lets the model see the future | `random_vs_time` in a thread | `ml/compare.py` |
| **Train** | trains in a thread; the chart (loss, validation AUC) and the log grow after every epoch; then shows the test results, the baselines, the threshold and each hotel. The button is disabled while training | `TrainController.start` -> `train_run`; `QueueCallback` -> queue -> `TrainView.poll` | `controllers/train_controller.py`, `ml/pipeline.py`, `views/train_view.py` |
| **Export bundle** | saves the model + encoder + threshold + sha256 into the next `bundles/vN` and the run (with every epoch) into the database | `Bundle.save`, `RunRepository.add` | `ml/bundle.py`, `data_access/repositories.py` |

What `train_run` does, in order (stage 5): load the bookings -> drop the leaking columns -> split
by arrival date (train until Dec 2016, validation Jan-Mar 2017, test Apr-Aug 2017) -> fit the
encoder on the training part only -> train with mini-batches and early stopping -> choose the
threshold by cost on validation -> measure on test, against "nobody cancels" and a simple rule ->
each hotel alone.

Tests: `test_leak.py`, `test_time_split.py`, `test_encoder.py`, `test_logistic.py`,
`test_mlp.py`, `test_cost.py`, `test_pipeline.py`, `test_bundle.py`.

## Command-line tools

| Command | What it does |
|---|---|
| `python download_data.py` | downloads the bookings once |
| `python train.py logistic` / `mlp` | trains, prints everything, saves `bundles/vN`, writes the run to the database |
| `python train.py compare` | random split vs split by time |
| `python server/make_cert.py [ip]` | the server's certificate and key, once |
| `python add_user.py NAME reception\|admin` | a new user; the password is asked, never typed on the command line |
| `python deploy.py vN` | (admin) the running server switches to `bundles/vN` |

---

## Server

The server answers one JSON line with one JSON line, over TLS. Every client gets its own
thread; the login is remembered per connection (the "session").

| Request (`cmd`) | Who | What it does | Answer |
|---|---|---|---|
| `login` | anyone | checks the name and bcrypt password; 5 wrong tries lock the user for 15 minutes | `{"ok": true, "role": "reception"}` |
| `booking` | logged in | checks every field, computes the risk, finds the 3 reasons, saves the booking | `{"ok": true, "cancel_prob": 0.835, "reasons": [...], "flag": false}` |
| `date` | logged in | all bookings of one arrival day, riskiest first, and the expected number of cancellations (the sum of the risks) | `{"ok": true, "day": ..., "count": 2, "expected": 1.8, "bookings": [...]}` |
| `deploy` | admin | loads `bundles/<folder>`, checks its sha256, swaps the model; a broken bundle is refused and the old one stays | `{"ok": true, "version": ...}` |

Every error is `{"ok": false, "error": CODE, "message": TEXT}`:

| Code | When |
|---|---|
| `bad_request` | not JSON, no `cmd`, an unknown `cmd`, a broken bundle |
| `unauthorized` | not logged in, a wrong password, a locked user, deploy without admin |
| `invalid_field` | a field is missing, of the wrong type, out of range, or not allowed (`reservation_status`) |
| `no_model` | no bundle is loaded yet |
| `too_large` | a line over 8 KB (then the connection is closed) |
| `busy` | 20 clients are already connected |

Security, layer by layer: TLS (nobody can read or change the messages; the client checks the
certificate); bcrypt passwords with a lock and a dummy check for unknown names; a role per user;
every field checked against a range; SQL only with `?` parameters; 8 KB lines; 10 s timeout for a
silent client; at most 20 clients; deploy only by folder name inside `bundles/`, with a sha256
check. Code: `server/`. Tests: `test_auth.py`, `test_fields.py`, `test_server.py`,
`test_layers.py`.

---

## Reception

| Screen / control | What it does | Inside |
|---|---|---|
| Log in | user + password; wrong -> the reason in red | `ReservationsApp.login` -> `ReservationsController.login` -> `cmd: login` |
| **Booking** tab: the form | reference, arrival date (YYYY-MM-DD), country (3 letters), hotel, how it was booked (segment), deposit, lead time, nights, adults, children, price, special requests | `BookingTab` |
| More details | the rarer fields in a second column (channel, customer type, meal, room type, babies, returning guest, earlier cancellations and stays, waiting list, agent) - they start with normal values | `BookingTab.toggle` |
| **Compute risk** | the risk (0-1) in big letters and a bar; red above the threshold (with the advice "send a reminder or ask for a deposit"), orange above 0.5, green below; the 3 reasons, each with + (raises the risk) or - (lowers it) | `cmd: booking` -> `check_booking` -> `Encoder.transform` -> `model.predict_proba` -> `Explainer.reasons` |
| a wrong field | letters in a number field -> "numbers only, please" (the server is not asked); out of range -> the server's `invalid_field: lead_time` | `BookingTab.submit`, `check_booking` |
| **Arrival day** tab: Show | every booking scored for that day, riskiest first, and "about X expected to cancel" - the hotel can plan how many rooms to over-book | `cmd: date` -> `BookingRepository.by_date`, `forecast` |
| Export CSV | saves the day's table (ref, arrival, nights, segment, deposit, risk); the status bar says how many were saved | `ReservationsController.export_csv` |
| after a quiet minute | the server closed the quiet connection; the next click opens a new one and logs in again by itself | `ReservationsController.connect` / `send` |

Tests: `test_server.py` (login, booking, date, bad inputs, a quiet connection), `test_layers.py`
(`ml/` never imports tkinter, socket, ssl or sqlite3 - the machine learning knows nothing about
windows, the network or the database).

---

## The database (`hotelcancel.db`)

| Table | One row per | Written by |
|---|---|---|
| `users` | user: name, bcrypt hash, role, failed tries, locked until | `add_user.py`, `Auth.login` |
| `runs` | training: model, test AUC, threshold, bundle folder, time | `train.py`, Export bundle |
| `epochs` | epoch of a run: train loss, validation loss, validation AUC | the same |
| `bookings` | booking scored by the reception, with its risk and who scored it | the server (`booking`) |

Look inside with any SQLite viewer (for example "DB Browser for SQLite"), or:

```bash
python -c "import sqlite3; print(sqlite3.connect('hotelcancel.db').execute('select model, test_auc, threshold, folder from runs').fetchall())"
```
