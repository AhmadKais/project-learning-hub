# The ready-made code, explained

`starter/` has every file of the project. The important functions are empty and you write them
stage by stage ([`06_solve/`](../06_solve/README.md) explains each one). **Everything else is
given** - and it is still your project: the examiner can point at any line and ask "what does
this do?". This page explains all of it, file by file.

The full list of files and functions, with who writes what: [`files.md`](files.md).

## How the parts talk to each other

```
 training station (machine A)                 server (machine B)                   the agent
 run_station.py / train.py                    run_server.py                        run_client.py
   Station, TrainTab (views/)                   CreditServer (server/credit_server.py)  DeskApp, RiskTab,
     |                                            | one thread per client               CustomerTab (views/)
   TrainController (controllers/)               CreditController (server/controller.py)    |
     | thread + queue                             |  Auth (tokens), ScoringService         DeskController
   ml/pipeline.train_both                         |                                          |
     |                                            |                                        CreditClient
   save_bundle -> bundles/current                 |   <--- TLS, one JSON line each way ----+
     |                                            |
   deploy.py / Deploy button ---- TLS ------->  deploy: unpack -> bundles/server
                                                  |
   creditdefault_training.db                    creditdefault_server.db  <-- score_month.py fills the risk list
   (runs, epochs)                               (scores, users, login_attempts, exports)
```

"Machine A" and "machine B" are **two programs**, each with its own database file. On one
computer you run them in two terminals - this is how the project is checked. A second computer
is optional.

The rule behind the folders (MVC + layers): a window (`views/`) only shows things and calls a
controller; a controller talks to the server or to `ml/`; only `data_access/` writes SQL; only
`server/` listens on a socket. `tests/test_controllers_layers.py` checks it.

---

## The programs you run (the project folder)

### `config.py`
Every setting in one place. The data and report paths; `BUNDLE_DIR` (`bundles/current`, where
machine A writes) and `SERVER_BUNDLE` (`bundles/server`, what machine B loads) - two folders, so
the server never reads a half-written bundle; the two database files. The fields of the UCI file
(`PAY_COLS` - the file has no `PAY_1`; `BILL_COLS`, `PAID_COLS`, `AMOUNT_COLS` get the signed
log); the codes of `EDUCATION` and `MARRIAGE`; `SENSITIVE` (sex, age, marriage);
`TREND` and `USE_SENSITIVE` (the choices made in `evaluate.py`); `SEED` and `PARTS`
(70/15/15). The training settings and the grids (`LRS`, `LAMBDAS`, `HIDDEN`, `NET_LRS`), epochs
and patience. The money: `CALL_COST` 10, `MISS_COST` 50. `RISK_LIST_PART` (the top 10%),
`CLEARLY_BETTER` (the network becomes the main model only if its validation AUC is 0.01 higher).
The server: `HOST`, `PORT` 5100, `MAX_LINE` 8 KB (a manager's deploy may be 2 MB), 20 clients,
20 messages a second, 10 s timeout, tokens valid 60 minutes, 5 wrong passwords lock 15 minutes.

### `analyse.py` (stage 1)
Looks at the data before any model and writes `reports/analysis.md`: how many customers and bad
rows, the default rate (22.1% - so "everyone pays" is right 77.9% of the time), the default rate
by education, age, sex and this month's status, how many have growing late payments, a histogram
of the bills before and after the signed log, and the 8 fields that move with default the most.
`rate_table` builds one of those tables.

### `evaluate.py` (stages 4-5, about 3 minutes)
The experiment chapter, written to `reports/results.md` with its pictures. It tunes both models
on the validation customers (`grid_logistic`, `grid_network`), trains with and without the trend
features and keeps the better, draws the learning curves, chooses the threshold by cost and
shows how other prices move it, and only then opens the **test** customers once: every model at
0.5 and at its own threshold, the ROC curves, how much the two top-10% lists agree, and our
logistic regression against scikit-learn's (if it is installed).

### `check_fairness.py` (stage 5)
Trains twice - with sex, age and marriage in the model and without - and writes
`reports/fairness.md`: for every group (sex, age band, marriage) the real default rate, AUC, the
share called, the payers called by mistake (FPR) and the defaulters missed (FNR), and the gaps.

### `check_balance.py` (stage 4)
An open question of the proposal: should a defaulter count more in the loss (class weights), or
is moving the threshold enough? Trains both models with weight 1 and with payers/defaulters
(about 3.5) and writes `reports/balance.md`. The answer: the gain is too small, so the threshold
does the balancing. The learning rate is divided by the mean weight - without that the weighted
model jumps around, which would be a learning-rate problem, not a result.

### `train.py`
Machine A without the window: trains both models with the settings in `config.py`
(`TrainController.train`), reads the queue until "done" or "error", prints the validation AUCs,
the main model and the threshold, and leaves the bundle in `bundles/current`.

### `run_station.py`
Opens the training station window: `Station(TrainController(config, Database(TRAIN_DB)))`.

### `make_cert.py` - `make_cert`
Makes `cert.pem` (public) and `key.pem` (the server's secret) once, with the `openssl` program.
`subjectAltName=IP:...` writes the server's address into the certificate - the client checks it.
On Windows `openssl` comes with Git (`C:\Program Files\Git\usr\bin`).

### `add_user.py`
`python add_user.py dana agent` (or `manager`). Asks for the password twice with `getpass`
(nothing on the screen or in the terminal history), refuses fewer than 8 characters or two
different typings, stores only the bcrypt hash in the server's database. Running it again for
the same name replaces the password (`INSERT OR REPLACE`).

### `run_server.py`
Builds the server from its parts (dependency injection): the database, the users table, `Auth`,
the scores table, the controller (which loads `bundles/server` if there is one) and the server.
Prints the model it runs, or "none - deploy one". An optional argument is the address to listen
on (for a second computer). Ctrl+C closes the socket.

### `deploy.py`
`python deploy.py boss` - sends `bundles/current` to the running server. Asks for the password,
logs in, refuses if the account is not a manager, then sends `model.json` and `meta.json` in one
`deploy` message (`TrainController.deploy`). The server checks the bundle in a new folder and
keeps the old model if anything is wrong.

### `make_month_file.py`
Writes `data/this_month.csv`: the 4,500 test customers **without** the answer column, as if they
were this month's customers. This is how the project simulates "a new month" with an old dataset.

### `score_month.py`
Machine B, once a month: loads the deployed bundle (`load_bundle(SERVER_BUNDLE)`), reads the month
file (`read_customers(..., with_label=False)`), computes every customer's risk and three reasons,
and saves them all in one transaction (`ScoreRepository.save_many`). The agents' risk list is
the top 10% of these. A customer scored again keeps the name of the agent who already called.

### `run_client.py`
Opens the agent's window: `DeskApp(DeskController(config))`.

---

## `controllers/` - between the windows and the rest

### `controllers/credit_client.py`
The client side of the protocol. **You write `send`**; the rest is given:

- `ServerError` - every problem as one exception with a `code` (`invalid_field`,
  `unauthorized`, ...) and, for a bad field, the `field` - so the window can paint that box red.
- `CreditClient.__init__` - the address, a timeout, and an SSL context with `cert.pem`: the client
  talks only to the server that has the matching `key.pem`. `token` is empty until login.
- `connect` - a TCP connection wrapped in TLS (`server_hostname` makes TLS check the address in
  the certificate), and `reader` to read whole lines.
- `exchange` - connects if needed, sends one JSON line, reads one line back. `send` calls it and
  tries once more when the server closed a quiet connection.
- `login` - sends the name and password; keeps the **token** the server returns. Every later
  message carries the token, so a new connection does not need the password again.
- `score`, `risk_list`, `contacted`, `export`, `model` - one method per request; `score` adds
  the customer number only when one was typed (only then is the score saved).
- `deploy` - reads `model.json` and `meta.json` and sends them as text.
- `close` - closes the connection.

### `controllers/desk_controller.py`
Between the agent's windows and the client. **You write `to_customer` and `export`.** Given:
`WORDS` turns an error code into words for the agent ("The system is not ready yet" for
`no_model`). `message` builds the status-bar text. `login` refuses empty boxes before asking the
server, makes a client for the typed server address and keeps it only if the login worked.
`score`, `risk_list`, `contacted`, `model` pass the request on; `close` closes the client.
`make_client` is a parameter so the tests can give a fake client.

### `controllers/train_controller.py`
**You write `train`.** Training runs in a thread, so the window does not freeze; the thread never
touches a widget (Tkinter is not thread safe) - it puts messages in `self.q`, and the window
reads them with `after()`.

- `LiveChart` - a callback whose `on_epoch_end` puts `("epoch", model, epoch, logs)` in the
  queue (Observer pattern: the training loop does not know who listens).
- `__init__` - the settings, the runs table, the queue, the data (loaded on the first training)
  and the last result.
- `start` - runs `train(settings)` in a daemon thread (closing the window does not wait for it).
- `chart_data` - for the "ROC and threshold" tab: the ROC points of both models and the cost of
  every threshold for the main model, on the validation customers.
- `deploy` - logs in to the server, refuses unless the role is `manager`, sends
  `bundles/current`, returns the version the server now runs.

---

## `data_access/` - the databases

### `data_access/schema.sql`
Both databases use the same schema (each uses its own tables). Training: `runs` (model,
settings as JSON, validation AUC, threshold - `CHECK` keeps it between 0 and 1) and `epochs`
(the curves; `ON DELETE CASCADE` removes them with their run). Server: `scores` (one row per
customer - `customer_ref` is the key, so a new month replaces the old score; the risk, call or
not, the reasons as JSON, the model version, who called and when), an index on the risk (the
risk list is "the riskiest first"), `users` (role only `agent` or `manager`),
`login_attempts` (every try, for the lock) and `exports` (who exported how many rows - the
proposal promises every export is written down).

### `data_access/db.py` - `Database`
Opens SQLite once with the settings we always want: rows as dicts (`row_factory`), foreign keys
ON (without it CASCADE does nothing), WAL for a file (faster, readers do not wait), and the
schema. One `threading.Lock` makes the server's threads take turns. `write` runs one statement
in a transaction and returns the new row's id; `write_many` runs many rows in ONE transaction (one
commit for 4,500 scores, not 4,500 commits); `read` returns a list of dicts.

### `data_access/repositories.py`
All the SQL, one class per group of tables (Repository pattern). **You write
`ScoreRepository.risk_list` and `mark_contacted`.** Given:

- `RunRepository` - `start` (a new run with its settings), `add_epoch`, `finish` (the
  validation AUC and threshold), `epochs` (the curve of one run), `all` (every run, newest first).
- `ScoreRepository.save_many` - upsert: a new score for a known customer replaces the risk,
  reasons and version, but keeps `contacted_by` (`ON CONFLICT ... DO UPDATE`). `find` one
  customer; `count` the scored customers.
- `UserRepository` - `add` (or replace), `find`, `log_attempt` (every login try),
  `fails_since` (failed tries in the last 15 minutes after the last good one - the lock), and
  `log_export` / `exports` (the export log).

Every query uses `?` parameters, never text glued into SQL (no SQL injection).

---

## `ml/` - the machine learning (mostly yours)

`ml/metrics.py`, `ml/trainer.py` and `ml/threshold.py`'s two methods are yours (stages 3-4).
Given:

- `ml/loader.py` - `RANGES` (the allowed values: a limit from 1 to 10 million, age 18-100,
  late months -2..9, ...), `DataError` and `range_of` (which range a field uses: every `PAY_AMT`
  is "paid", every `BILL` a bill, every other `PAY` a late status).
- `ml/preprocess.py` - `Preprocessor.__init__` (the settings; `mean` and `std` empty until
  `fit`), `col` (one column by name), `to_dict` / `from_dict` (the preprocessor saved in the
  bundle as plain JSON and built again on the server - the same feature code in training and
  serving).
- `ml/models.py` - `Classifier` is the common interface (Strategy pattern): every model has
  `forward`; they share `step`, `loss`, `error`, `predict_proba` (= `forward`),
  `get_params` / `set_params` (the arrays by name, for early stopping and the bundle). `params`
  and `weights` name the arrays (only `weights` get L2); `pos_weight` is the class weight.
  `EveryonePays` is the baseline - the same small risk for everyone. The constructors: `LogisticGD`
  starts from zeros; `SmallMLP` starts `W1` randomly with size `sqrt(2 / n)` (He start for ReLU)
  and a fixed seed.
- `ml/callbacks.py` - `Callback` (does nothing; `stop` asks the loop to end); `HistoryLogger`
  keeps every epoch's numbers and can also save each row (the station writes them to the
  database); `EarlyStopping.__init__` and `restore` (puts the best weights back).
- `ml/tuning.py` - `fit_logistic` and `fit_network` train one model with early stopping and
  return it with its best epoch; `grid_network` tries every hidden size and learning rate and keeps
  the best validation AUC. (`grid_logistic` is yours.)
- `ml/threshold.py` - `ThresholdPicker.__init__` (the two prices and the grid 0.01-0.99), `table`
  (the cost at every threshold, for the chart), `call_everyone_cost` and `call_nobody_cost` (the
  two simple strategies to compare with).
- `ml/fairness.py` - `age_band`, `groups_of` (every customer's sex, age band and marriage in
  words) and `gap` (largest minus smallest). (`by_group` is yours.)
- `ml/explainer.py` - `MONTHS` and `words`: a feature in an agent's words ("2 months late now",
  "bill is 96% of the limit", "late payments are growing"); `Explainer.__init__` keeps the
  logistic weights - the reasons come from the logistic model, which can be explained.
- `ml/bundle.py` - `NEEDED` (the keys a model file must have), `BundleError`, `sha` (sha256 of a
  file) and `unpack`: a bundle that came over the network is written to a **new** folder and
  checked there; if anything is wrong the folder is deleted and the old model stays.
- `ml/scorer.py` - `BadCustomer` (with the bad field's name), `ScoringService.__init__` (builds the
  preprocessor and both models from the bundle) and `risks` (the main model's risk for many
  customers at once - `score_month.py` uses it).
- `ml/pipeline.py` - `Data` loads and splits the customers once; `features` fits the
  preprocessor on the training customers only; `train_both` trains both models, picks the main
  one (the network only if clearly better) and the threshold; `default_settings` reads them from
  `config.py`.
- `ml/charts.py` - pictures for the reports without opening a window (`Figure`, not pyplot):
  `save`, `roc`, `cost_curve`, `learning_curves`, and `table` (a markdown table).

---

## `server/` - the TLS server

### `server/auth.py`
**You write `Auth.login` and `Auth.who`.** Given: `hash_password` (bcrypt with a new salt),
`DUMMY` (a hash checked when the name does not exist, so the answer takes as long as for a real
user - nobody learns which names exist by timing), `Auth.__init__` (the users table, the
settings, a clock the tests can replace, the tokens in memory and their lock) and `locked` (5
failed tries in the last 15 minutes).

### `server/controller.py`
**You write `handle`, `score`, `contacted` and `deploy`.** Given:

- `NEEDS` - the role each command needs (`deploy` only for a manager).
- `REF` - a customer number is `C` and digits, never a name or an ID number (privacy).
- `BadField` and `error` - an error answer, with the bad field when there is one.
- `CreditController.__init__` - loads `bundles/server` if it is there; without it the server
  still runs and answers `no_model` until a manager deploys.
- `login` - asks `Auth`; returns the token and the role, or why it failed.
- `ref` - checks a customer number when one is needed (or allowed).
- `risk_list` - the top 10% and how many customers are scored.
- `export` - the same rows, and writes the export in the log.
- `model` - the version, the main model, the threshold and the results the server runs.

### `server/credit_server.py`
**You write `serve_client`.** Given: `__init__` (the TLS context with `cert.pem` and `key.pem`,
`slots` - at most 20 clients - and the port; port 0 = any free port, for the tests), `send`
(one JSON line), `client_thread` (runs in the client's own thread: the timeout, the TLS
handshake, a free slot or `busy`, then `serve_client`; the slot is given back and the connection
closed in `finally`), `start` (opens the listening socket), `serve_forever` (accept, start a
thread, repeat) and `close`.

---

## `views/` - the windows (all given)

### `views/style.py`
The look of all windows. The colours are the 5 lines at the top (`MAIN` bank blue, `BAD` red,
...) - change them to make the project yours. `fonts` makes named fonts (`Title`, `Big`,
`Bold`, `Large`) kept in `root.fonts` (otherwise Python deletes them and Tk forgets them).
`theme` sets the ttk "clam" theme in these colours, with `Accent.TButton` for the main button
of each screen and tables with coloured headings. `plain_tk` gives plain tk widgets the same
colours. `charts` sets matplotlib's colours and grid. `apply` does it all and draws the title bar;
`status_bar` adds the bottom line.

### `views/widgets.py`
`Table` - a `Treeview` with headings, column widths and a scroll bar; `show` replaces the rows
(every second row shaded). `Chart` - a matplotlib figure inside Tk (`FigureCanvasTkAgg`);
`draw` redraws it.

### `views/station.py` - `Station`
The training station: three tabs. **Train** (`TrainTab`); **ROC and threshold** (`show_roc`:
the ROC curves of both models and the cost of every threshold with the chosen one dashed - drawn
after each training); **Runs** (`show_runs`: every training from the database). `status`
writes in the bottom bar, red for an error. `after_training` refreshes both.

### `views/train_tab.py` - `TrainTab`
The settings (trend features, sensitive fields, the two learning rates, lambda, hidden neurons -
with the grid values in the drop-down lists), Train both, the result, and the deploy box.
`COLORS` gives each model its colour. `settings` reads and checks the boxes (rates above 0,
hidden 1-256). `train` disables the button and starts the thread. `poll` (every 300 ms) takes the
epochs from the queue, redraws loss and AUC of both models (`draw`), and on "done" shows the
result, enables the button and calls `on_done`; on "error" shows it. `deploy` sends the bundle
with the manager's name and password and shows the version - or why it failed.

### `views/desk_app.py` - `DeskApp`
The agent's window. `show_login` builds the login form (server, user name, password; Enter in
the password box logs in). `connect` logs in; on success it removes the form, builds the two tabs,
loads the risk list and writes the model and threshold in the status bar. `status` writes the
bottom bar - and when the controller has dropped the client because the login is too old (60
minutes), it removes the tabs and calls `show_login` again. `quit_app` closes the connection,
then the window.

### `views/risk_tab.py` - `RiskTab`
The risk list: the top 10% with their risk, three reasons, who called and when. `refresh` loads
it. `mark` sends "I called this customer" for the chosen row - if another agent was faster the
answer says so, and nobody is called twice. `export` asks where to save and writes the list to a
CSV on this computer; the server writes the export in its log.

### `views/customer_tab.py` - `CustomerTab`
Score one customer by hand. `MONTHS` and the boxes (limit, sex, education, marriage, age, and for
6 months: months late, bill, paid). `EXAMPLE` is a customer 2 months late with a growing bill -
the Example button fills it (`example`). `score` clears the red boxes, sends the texts; on an error it paints
the bad box red and shows why; on success the risk (red = call, green = no call), the decision
and the three reasons. With a customer number the score is also saved to the risk list.
