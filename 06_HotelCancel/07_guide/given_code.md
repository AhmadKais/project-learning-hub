# The ready-made code, explained

`starter/` has every file of the project. The important functions are empty and you write them
stage by stage ([`06_solve/`](../06_solve/README.md) explains each one). **Everything else is
given** - and it is still your project: the examiner can point at any line and ask "what does
this do?". This page explains all of it, file by file.

The full list of files and functions, with who writes what: [`files.md`](files.md).

## How the parts talk to each other

```
 training station (machine A)          server (machine B)                reception
 run_trainer.py                        run_server.py                     run_client.py
   TrainView  (views/)                   BookingServer (server/server.py)   ReservationsApp (views/)
     |                                     | one thread per client            |
   TrainController (controllers/)        BookingController                 ReservationsController
     | thread + queue                      |   Auth, check_booking            | TLS socket, JSON lines
   ml/pipeline.train_run                   |   Bundle + Explainer   <---------+
     |                                     |
   Bundle.save -> bundles/v1  ----------> Bundle.load (run_server.py bundles/v1, or deploy.py v1)
                                           |
                           hotelcancel.db  (users, runs, epochs, bookings)
```

"Machine A" and "machine B" are **two programs**. On one computer you simply run them in two
terminals - this is how the project is checked. A second computer is optional.

The rule behind the folders (MVC + layers): a window (`views/`) only shows things and calls a
controller; a controller talks to the server or to `ml/`; only `data_access/` writes SQL; only
`server/` opens a listening socket.

---

## The programs you run (the project folder)

### `config.py`
All the settings in one place, so no number is hidden inside the code: the paths of the data file,
the bundles folder, the database and the certificate; the server's `HOST` and `PORT` (5050);
`MAX_LINE` (8 KB - a longer message is refused); `TIMEOUT` (10 s - a client that says nothing for
10 seconds is disconnected); `MAX_CLIENTS` (20); `MAX_FAILS` and `LOCK_MINUTES` (5 wrong
passwords lock a user for 15 minutes); and the money used to choose the threshold
(`ROOM_PRICE` 100 €, `COMPENSATION` 300 €). `ROOT` is the folder of `config.py`, so the programs
work from any folder.

### `download_data.py`
Downloads the 119,390 bookings (17 MB) into `data/hotel_bookings.csv`, once. A small sample
(`data/sample_bookings.csv`) is already in the folder for the tests.

### `train.py` - `next_version`, `main`
Training without the window. `python train.py mlp` (or `logistic`) runs `train_run` from
`ml/pipeline.py` and prints every epoch, the baselines, the test results, the threshold and the
result of each hotel. Then it saves the bundle in a new folder: `next_version()` counts the
folders in `bundles/` and returns the next number, so the first run makes `bundles/v1`, the
next `bundles/v2`. The run and its epochs are written to the database (`RunRepository.add`).
`python train.py compare` prints the random split against the split by time.

### `run_trainer.py`
Opens the training station window: `TrainView(TrainController(connect(DB_PATH)))`.

### `server/make_cert.py` - `make_cert`
Makes the server's certificate (`cert.pem`, public) and private key (`key.pem`, secret) once, by
running the `openssl` program. `subjectAltName=IP:...` writes the server's address into the
certificate - the client checks it. On Windows `openssl` comes with Git
(`C:\Program Files\Git\usr\bin`).

### `add_user.py`
`python add_user.py dana reception` (or `admin`). Asks for the password with `getpass` (nothing
is shown on the screen, and it never stays in the terminal history), refuses fewer than 8
characters, hashes it with bcrypt and saves the user.

### `run_server.py` - `main`
Builds the server from its parts - this is where the objects meet (dependency injection):
`connect()` opens the database, `Auth` gets the users table, `BookingController` gets `Auth`, the
bookings table and the bundles folder. `python run_server.py bundles/v1` loads that bundle first.
An optional second argument is the address to listen on (for a second computer). Then
`serve_forever()` waits for clients until you press Ctrl+C.

### `deploy.py`
An admin switches the running server to another bundle without stopping it:
`python deploy.py v2`. Asks for the admin's name and password, logs in, sends
`{"cmd": "deploy", "folder": "v2"}`. The server accepts only a folder **name** inside `bundles/`
(never a path like `../x`), checks the bundle's sha256 and keeps the old model if anything is
wrong. A reception user gets `unauthorized: admin only`.

### `run_client.py`
Opens the reception window: `ReservationsApp(ReservationsController(host, PORT, CERT))`.
`python run_client.py 192.168.1.20` connects to another computer.

---

## `controllers/` - between the windows and the rest

### `controllers/reservations_controller.py`
The reception's side of the network. **You write `send`**; the rest is given:

- `ServerError` - one exception for every problem the window must show (wrong password, a bad
  field, the server is gone).
- `__init__` - keeps the address and makes an SSL context with the server's `cert.pem`
  (`cafile`). Because of it, the client talks only to the real server: someone in the middle
  without `key.pem` cannot pretend to be it.
- `connect` - opens a TCP connection, wraps it in TLS (`server_hostname` makes TLS check the
  address in the certificate) and makes `self.file`, so a whole line can be read with
  `readline()`. If you were logged in before (`self.login_msg`), it logs in again at once,
  because a new connection is a new session on the server.
- `exchange` - one message out as one JSON line ending with `\n`, one line back. `send` uses it.
- `login` - sends the name and password. After a good answer it remembers the login message
  **only in memory** (never on disk), so `connect` can log in again when the server closed a quiet
  connection.
- `score`, `day` - the two reception requests: a booking (`cmd: booking` plus all its fields) and
  an arrival day (`cmd: date`).
- `export_csv` - writes the rows of the arrival-day table to a CSV file with `csv.DictWriter`
  (only the 6 columns the hotel needs; `extrasaction="ignore"` drops the rest).
- `close` - closes the connection when the window closes.

### `controllers/train_controller.py`
The training station's controller. Training takes seconds to minutes, so it runs **in a thread**
- otherwise the window freezes. But Tkinter is not thread safe: only the window's own thread may
touch a widget. So the thread never touches the window. It puts messages in a `queue.Queue`, and
the window reads the queue every 200 ms (`after()`).

- `QueueCallback` - a callback (the same idea as `EarlyStopping`) whose `on_epoch_end` puts
  `("epoch", epoch, logs)` in the queue. This is the Observer pattern: the trainer does not know
  who listens.
- `TrainController.__init__` - the runs table, the path of the data, the queue, the last bundle
  and result.
- `leak_check` - loads the bookings, takes the training months only, and returns the 10 columns
  that guess the answer best alone (`LeakCheck.scores`). It runs in the window's thread, so the
  window waits a few seconds.
- `compare` - runs `random_vs_time` in a thread and puts `("compare", result)` or
  `("error", text)` in the queue.
- `start` - runs `train_run` in a thread with the settings from the window and a
  `QueueCallback`, then puts `("done", result)` - or `("error", text)` if anything failed, so the
  window can show it and enable the Train button again. `daemon=True`: closing the window does
  not wait for the thread.
- `export` - saves the last bundle into the next `bundles/vN` folder and writes the run to the
  database. No training yet -> `None`, and the window says "train a model first".

---

## `data_access/` - the database

### `data_access/schema.sql`
The four tables. `users` (name UNIQUE, the bcrypt hash, the role - only `reception` or `admin`,
checked by `CHECK`; `fails` and `locked_until` for the lock). `runs` (one row per training:
model, test AUC, threshold, folder, time) and `epochs` (the curve of every run - `run_id` points
to `runs`). `bookings` (every booking the reception scored, with its risk and the user who
scored it). `idx_bookings_arrival` is an index: finding the bookings of one day does not read the
whole table. `CREATE TABLE IF NOT EXISTS` makes it safe to run every time.

### `data_access/db.py` - `connect`
Opens the SQLite file and runs `schema.sql`. `row_factory = sqlite3.Row` lets the code write
`user["role"]` instead of `user[3]`. `check_same_thread=False` lets the server's threads share
the connection - safe here because every write takes `LOCK` (below). `journal_mode=WAL`: saving
is faster and readers do not wait for a writer.

### `data_access/repositories.py`
**You write the methods.** Given: `LOCK` - one `threading.Lock` for all writes, so two server
threads never write at the same moment - and the three classes with their constructors
(`UserRepository`, `BookingRepository`, `RunRepository`). Each class gets the connection from
outside (`__init__(self, con)`), so the tests can give it a database in memory. All SQL uses `?`
parameters - never f-strings - so a name like `x'; DROP TABLE users;--` is just a strange name
(no SQL injection).

---

## `ml/` - the machine learning (mostly yours)

`ml/evaluator.py` (AUC, F1, the cost of a threshold) and `ml/pipeline.py` (the whole training
run) are entirely yours - see stages 3 and 5 in [`06_solve/`](../06_solve/README.md). The given
parts are the classes' constructors, the constants and one file:

- `ml/dataset.py` - `MONTHS`: the month names in order, to turn "March" into 3.
- `ml/encoder.py` - `NUMBERS` (12 number columns), `CATEGORIES` (10 text columns),
  `GROUPED` (country and agent - rare values become "other"); `Encoder.__init__` keeps
  `min_count` (500: a value seen fewer times is "other") and empty `values`, `mean`, `std` until
  `fit`.
- `ml/leak_check.py` - `AFTER_BOOKING`: the columns written after the booking is made
  (`reservation_status` is the answer itself). `LeakCheck.__init__` keeps the limit (0.98).
- `ml/models.py` - `Model` is an abstract class (ABC): every model must have `forward` and
  `backward`, and they share `step`, `loss`, `get_params`, `set_params`. `predict_proba` is just
  `forward`. `kind`, `params` and `weights` name the model and its arrays (the bundle saves
  them by these names; only `weights` get L2). `LogisticGD.__init__` starts from zeros.
  `MLP.__init__` starts `W1` with random numbers of size `sqrt(2 / n_features)` (He
  initialisation, good for ReLU) and a fixed `seed`, so two runs give the same result.
- `ml/callbacks.py` - `Callback` is abstract with one method, `on_epoch_end`; the constructors of
  `EarlyStopping` (patience 8, watching `val_auc`, best so far -1) and `HistoryLogger`.
- `ml/trainer.py` - `Trainer.__init__`: the model, learning rate, epochs, batch size,
  callbacks, a random generator with a seed (the same shuffles every run) and `stop` (a callback
  sets it to end the training).
- `ml/time_split.py` - `TimeSplit.__init__`: validation from January 2017, test from April 2017.
- `ml/bundle.py` - `BundleError` (a missing or changed file) and `Bundle.__init__`: the model,
  the encoder, the threshold and an `info` dict travel together, because a model is useless
  without the encoder that made its inputs.
- `ml/explainer.py` - `NUMBER_WORDS` and `CATEGORY_WORDS`: how each feature is said in hotel
  words ("booked 120 days ahead", "deposit: Non Refund"); `Explainer.__init__` keeps the model,
  the encoder and the feature names.

### `ml/compare.py` - `by_hotel`, `logistic_score`, `random_vs_time`
Two checks from the proposal, given complete. `by_hotel` measures the AUC and the cancel rate of
each hotel alone on the test bookings - is the model good for both? `logistic_score` trains the
same small logistic model on three given parts and returns its test metrics. `random_vs_time`
does it twice: with a random split and with the split by time. The random split scores higher -
because it lets the model see the future - which is exactly why the project splits by time.

---

## `server/` - the TLS server

### `server/auth.py`
**You write `hash_password` and `Auth.login`.** Given: `DUMMY`, a bcrypt hash of a dummy
password. When the name does not exist, `login` still checks a password against `DUMMY`, so the
answer takes as long as for a real user - an attacker cannot learn which names exist by timing.
`Auth.__init__` keeps the users table, `max_fails` and the lock time in seconds.

### `server/fields.py`
**You write `check_booking`.** Given: `NUMBER_FIELDS` - every number field with its smallest and
largest allowed value (a lead time of 900 days or -3 adults is refused); `TEXT_FIELDS`; and
`OPTIONAL` (the booking reference). Anything else in the message - like `reservation_status` -
is refused, so the leak can never come back through the network.

### `server/controller.py`
**You write `error` and the methods.** Given: `NAME`, the pattern of a bundle folder name
(letters, digits, `_` and `-`, at most 40) - `deploy` refuses anything else, so a path cannot get
in; and `BookingController.__init__`, which keeps `Auth`, the bookings table and the bundles
folder, and loads a first bundle if one is given. No sockets here - so the tests can call
`handle` directly with a dict.

### `server/server.py`
**You write `read_line`, `answer` and `client`.** Given:

- `__init__` - keeps the controller and the limits, makes `slots`
  (`BoundedSemaphore(max_clients)` - at most 20 clients at once) and the server's SSL context
  with `cert.pem` and `key.pem`.
- `welcome` - runs in the new client's own thread: the TLS handshake (with the 10 s timeout, so a
  silent client cannot hold a thread), then takes a free slot. No slot -> it answers `busy` and
  closes. Then `client(conn)` serves the messages, and the slot is given back in `finally` even
  if something failed.
- `start` - opens the listening socket. Port 0 means "any free port" (the tests use it); the real
  port is read back with `getsockname()`.
- `serve_forever` - the main loop: `accept()` a connection, start a thread for it, wait for the
  next. One thread per client: a slow client does not stop the others.
- `close` - closes the listening socket; `accept()` then fails and the loop ends.

---

## `views/` - the windows (all given)

### `views/style.py`
The look of all windows in one place. The colours of the project are the 5 lines at the top
(`MAIN` teal, `BG` warm sand, `BAD` red, ...) - change them to make the project yours. `fonts`
makes named fonts (`Title`, `Big`, `Bold`, `Large`) that every widget can use by name; they are
kept in `root.fonts`, otherwise Python deletes them and Tk forgets them. `theme` sets the ttk
"clam" theme with these colours: buttons, the `Accent.TButton` style for the main button of each
screen, tabs, tables with coloured headings, entries, combo boxes, progress bars. `plain_tk`
gives plain tk widgets (`Text`, `Listbox`) the same colours, because they do not use ttk
themes. `charts` sets matplotlib's colours and grid. `apply` does all of this and draws the
coloured bar with the title on top; `status_bar` adds the line at the bottom.

### `views/widgets.py`
- `LiveChart` - a matplotlib figure inside Tkinter (`FigureCanvasTkAgg`) with two charts: train
  and validation loss, and validation AUC. `clear` starts a new curve, `add` adds one epoch and
  redraws (`draw`).
- `labeled_entry` - a label and an entry in one row of a grid; returns its `StringVar`.
- `labeled_combo` - the same with a read-only combo box (only the listed values can be chosen).

### `views/login_view.py` - `LoginView`
The login form: user, password (shown as `*`), the Log in button and a red message line.
`submit` passes the two texts to the app; `show_error` shows why it failed.

### `views/booking_tab.py` - `BookingTab`
Tab 1: the booking form and its result. `MAIN_CHOICES` and `MAIN_NUMBERS` are the fields the
reception fills every time, with normal starting values; `MORE_CHOICES` and `MORE_NUMBERS` are
the rest, hidden under "More details". `add_fields` builds the rows of the form. `toggle` shows or
hides the extra fields in a second column. `booking` reads every field and turns the numbers into
`int` (the price `adr` into `float`) - letters there raise `ValueError`, and `submit` then shows
"numbers only, please" without bothering the server. `show` paints the answer: the risk, a bar,
the three reasons with + or -, and advice when the risk is above the threshold. Colours: red
above the threshold, orange above 0.5, green below. `show_error` shows the server's message
(for example `invalid_field: lead_time`).

### `views/date_tab.py` - `DateTab`
Tab 2: one arrival day. `COLUMNS` are the table's columns. Show asks the server for the day;
`show` fills the table (riskiest first, every second row shaded) and the summary "N bookings,
about X expected to cancel" - the sum of the risks. `export` asks where to save and calls the
app, which writes the CSV.

### `views/reservations_app.py` - `ReservationsApp`
The reception window. First only the login form. `login` asks the controller; on success it
removes the form and builds the two tabs. `call` runs a request and shows any `ServerError` in a
message box instead of crashing. `score` sends the booking and gives the answer (or the error) to
the booking tab. `load_day` does the same for the date tab. `export` writes the CSV and says in
the status bar how many bookings were saved - or shows the error, for example when the file is
open in Excel. `quit_app` closes the connection, then the window.

### `views/train_view.py` - `TrainView`
The training station. On the left the settings (model, hidden neurons, learning rate, epochs and
the two prices) and four buttons; on the right the live chart and a log.

- `write` - adds a line to the log.
- `leak_check` - writes the 10 columns that guess the answer best; above 0.98 it marks
  "<-- leak!".
- `compare` - starts the random-vs-time comparison and starts reading the queue.
- `train` - reads the settings (letters -> a message box "numbers only"), clears the chart,
  **disables the Train button** (two trainings at once would mix their results), starts the
  thread and starts reading the queue.
- `poll` - every 200 ms takes all waiting messages from the queue: an epoch -> the chart and the
  log; the comparison -> the log; done or error -> `finished`. It calls itself again with
  `after(200, ...)` until its job ended.
- `finished` - enables Train again and writes the results: the test numbers, the baselines, the
  threshold and each hotel - or the error.
- `export` - saves the bundle and writes its folder in the log.
