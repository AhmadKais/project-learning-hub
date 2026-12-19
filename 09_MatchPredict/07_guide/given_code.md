# The ready-made code, explained

`starter/` has every file of the project. The important functions are empty and you write them
stage by stage ([`06_solve/`](../06_solve/README.md) explains each one). **Everything else is
given** - and it is still your project: the examiner can point at any line and ask "what does
this do?". This page explains all of it, file by file.

The full list of files and functions, with who writes what: [`files.md`](files.md).

## How the parts talk to each other

```
 training station (machine A)               server (machine B)                    the journalist
 run_station.py / train.py                  run_server.py                         run_client.py
   Station, TrainTab (views/)                 MatchServer (server/match_server.py)  ClientApp, PredictTab,
     |                                          | one thread per client             TournamentTab (views/)
   TrainController (controllers/)             MatchController (server/controller.py)     |
     | thread + queue                           |  Auth (tokens), Predictor,         ClientController
   ml/pipeline.train_model                      |  TournamentSimulator                    |
     |                                          |                                      MatchClient
   save_bundle -> bundles/current               |   <--- TLS, one JSON line each way ----+
     |                                          |
   deploy.py / Deploy button --- TLS ------>  deploy: unpack -> bundles/server
                                                |   add_result.py -> result: the ratings move
   matchpredict_training.db                   matchpredict_server.db
   (runs, epochs, ratings)                    (predictions, users, login_attempts)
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
Every setting in one place. `MATCHES_CSV` (the 50,093 matches), `REPORTS`; `BUNDLE_DIR`
(`bundles/current`, where machine A writes) and `SERVER_BUNDLE` (`bundles/server`, what machine
B loads) - two folders, so the server never reads a half-written bundle; the two database files;
`CERT` and `KEY`. `RENAMES` merges old states into today's team (Yugoslavia -> Serbia ...).
`OUTCOMES`. The time split: `FIRST_YEAR` 1995 (older matches only warm up the ratings),
`TRAIN_END` 2015, `VAL_END` 2019 - so validation is 2016-2019 and the test years are 2020 on.
`START_RATING` 1500. The grids: `KS`, `HS` and `IMPORTANCE` (how much more a World Cup match
counts than a friendly), `LRS`, `EPOCHS`, `PATIENCE`. `MODEL_VERSION`. The simulation:
`SIM_RUNS` 10,000, `MAX_SIM_RUNS` 50,000 (a bigger request is refused), `SEED`. The server:
`HOST`, `PORT` 5095, `MAX_LINE` 8 KB (`MAX_ADMIN_LINE` 2 MB for a bundle), 20 clients, 20
messages a second, 10 s timeout, tokens valid 60 minutes, 5 wrong passwords lock 15 minutes.

### `analyse.py` (stage 1)
Looks at the data before any model and writes `reports/analysis.md`: how many matches, teams and
bad rows; how the years split; the share of home wins, draws and away wins by match kind and
ground (a home team wins about 51%, on neutral ground about 43%); how often "always home win" is
right; the goal differences (a bar chart) and the matches per year; how many teams have fewer
than 30 matches (their ratings are less sure).

### `evaluate.py` (stages 4-5)
The experiment of the book, about 1.5 minutes. `grid_elo` tries 40 settings (5 K x 4 H x same K
or K by importance) on the validation years, then `grid_lr` the learning rate. It trains the
chosen setting with a `HistoryLogger` (the learning curve), compares the two baselines and our
model on validation and then on the test years - **opened once, here** - with log loss, Brier
and accuracy. Then calibration, the scores by continent and friendly / tournament, today's top
10 and the ratings over time, and the World Cup 2022 with the ratings from the day before it
(`Data(config, until="2022-11-20")`) - how much chance did we give Argentina? Last it writes the
bundle and times 1,000 predictions (target under 10 ms each).

### `train.py`
Machine A without the window: `python train.py [K] [H]` trains with that K and H (default 40 and
100, what `evaluate.py` chose), "same K" and lr 1.0. It calls `TrainController.train` directly
(not `start`, so no thread) and reads the queue until "done" or "error".

### `run_station.py`, `run_server.py`, `run_client.py`
Each builds the objects and starts one program. `run_server.py` (dependency injection: it makes
the `Database`, the repositories, `Auth` and `MatchController` and hands them in); an IP after it
(`python run_server.py 192.168.1.20`) is only for two computers; without `cert.pem` it stops and
says to run `make_cert.py`. `run_client.py` gives the window the path of the World Cup 2022 groups.

### `deploy.py`
`python deploy.py ADMIN [server-ip]`: asks for the password (not shown), then
`TrainController.deploy` sends `bundles/current` to the server. Prints the version the server now
runs, or "deploy failed: ...".

### `add_result.py`
`python add_result.py ADMIN HOME AWAY HOME_GOALS AWAY_GOALS [neutral]`: after a real match the
admin sends the result; the server's ratings learn from it at once (and keep it after a restart).
The goals must be whole numbers. A journalist gets "admins only".

### `add_user.py`
`python add_user.py NAME [journalist|admin]`: asks for the password twice (8 characters or more)
and stores only its scrypt hash and salt - never the password.

### `make_cert.py`
Runs `openssl` once to make `cert.pem` (public, every client checks the server with it) and
`key.pem` (secret, stays on the server). The certificate is for 127.0.0.1 and localhost, or the
IP you give. On Windows openssl comes with Git (`C:\Program Files\Git\usr\bin`).

---

## `ml/` - the model (no windows, no sockets, no SQL)

### `ml/matches.py`
`COLUMNS` (the file's 9 columns - a different file stops with `DataError`), `CONTINENTS` (which
regional tournaments belong to which continent). `Match` is one played match, frozen so nothing
can change it; `year` reads the year from the date. You write `outcome`, `load_matches`, `kind`,
`continents` and `split_years`.

### `ml/elo.py`
`EloRater` keeps `ratings` (team -> rating) with `k`, `h` (the home advantage in points),
`start` and `importance` (None = the same K for every match). `rating` gives a team's rating, or
`start` for a team never seen. `score` turns an outcome into 1, 0.5 or 0. `top` is the best n.
You write `expected`, `diff`, `k_of`, `update`, `run` and `logistic_loss`.

### `ml/softmax.py`
`SoftmaxGD` is softmax regression: `W` (2 features x 3 outcomes) and `b`, both starting at zero.
`forward` gives the three probabilities; `get_weights` / `set_weights` copy the weights (early
stopping keeps the best ones, the predictor loads them from the bundle). You write `features`,
`softmax`, `loss`, `backward`, `step` and `fit`.

### `ml/callbacks.py`
The Observer pattern: the training loop calls `on_epoch_end` of every `Callback` and does not
know what they do. `HistoryLogger` keeps every epoch's row (and, with `save`, writes it to the
database); `EarlyStopping.restore` puts back the best weights. You write
`EarlyStopping.on_epoch_end`.

### `ml/models.py`
The Strategy pattern - three ways to turn a rating gap into (home, draw, away) behind one
interface, `OutcomeModel` (`fit`, `predict_proba`). `FrequencyModel.predict_proba` gives the
training years' shares to every match (it knows nothing about the teams); `EloDrawModel.fit`
learns one fixed share of draws; `EloSoftmaxModel` is our model: the softmax with early stopping
and the callbacks. You write `FrequencyModel.fit` and `EloDrawModel.predict_proba`.

### `ml/evaluator.py`
`accuracy` (how often the most likely outcome happened) and `report` (log loss, Brier, accuracy
and n in one dict). You write `log_loss`, `brier`, `calibration` and `by_group`.

### `ml/tuning.py`
`gaps` runs Elo with one K and H over all the matches and gives the gap of every match;
`val_loss` trains the softmax on those gaps and scores the validation years; `grid_lr` tries the
learning rates. You write `grid_elo`.

### `ml/pipeline.py`
The steps the station, `train.py` and `evaluate.py` share. `Data` reads and checks the matches
(optionally only `until` a date), the outcomes `y`, the three year splits and each team's
continent. `importance_of` turns the window's "K by importance" into the `IMPORTANCE` table (or
None). `train_model` runs Elo over **all** the matches in time order (each gap uses only earlier
matches), then trains the softmax on the training years with validation for early stopping;
with `history` it also collects every team's rating after every match. `all_models` fits the two
baselines next to our model for the comparison table.

### `ml/simulator.py`
The Template Method pattern: `Stage.play` makes the fixtures, plays each one and asks who goes
on - `GroupStage` and `KnockoutStage` fill in the steps. `GroupStage` keeps its `groups`;
`KnockoutStage.fixtures` pairs 1 v 2, 3 v 4 ... You write `GroupStage.fixtures`,
`GroupStage.advance`, `KnockoutStage.advance`, `check_groups`, `TournamentSimulator.play` and
`TournamentSimulator.run`.

### `ml/bundle.py`
The bundle is `model.json` (version, K, H, start, importance, W, b, every rating, the continents)
and `meta.json` (version, date, results and the **sha256** of model.json). JSON, never pickle
(unpickling a file can run any code in it). `BundleError` is every reason to refuse one; `sha`
hashes a file. `unpack` writes a bundle that came over the network into a NEW folder and checks
it there; a bad one is deleted with the reason, so the old model stays. `save_ratings` writes
the ratings that new results moved back into the server's bundle with a new sha256, so a restart
keeps them. You write `save_bundle` and `load_bundle`.

### `ml/predictor.py`
Machine B's model. `Predictor` loads a bundle's model: the version, an `EloRater` with the saved
ratings, and a `SoftmaxGD` with W and b. `check` raises `UnknownTeam` for a name it has no rating
for. `predict` returns the three probabilities rounded, both Elo ratings and the version - this
is the answer the client gets. `top` is the ratings table. You write `probabilities` and
`add_result`.

### `ml/charts.py`
The pictures of the reports, with `Figure` and not `pyplot`, so no window ever opens: `save`,
`learning_curve` (train and validation loss, the best epoch dashed), `calibration`,
`ratings_over_time`, `grid` (validation loss for every K and H). `table` writes a markdown table.

---

## `data_access/` - the only place with SQL

### `data_access/schema.sql`
Six tables, made the first time a database opens. Training database: `runs` (K, H, importance,
lr, the losses), `epochs` (one row per epoch; `ON DELETE CASCADE`), `ratings` (every team's rating
after every match since 1990, with an index on team and date for the chart). Server database:
`predictions` (who asked, the match, the three probabilities, the version, and the `result`
filled in later), `users` (salt, hash, role), `login_attempts`. Every `CHECK` refuses wrong data
in the database itself (a probability above 1, a role that does not exist ...).

### `data_access/db.py`
`Database` opens the file with: `check_same_thread=False` (the server's threads share it) plus a
`Lock` so they take turns; rows that act like dicts; `foreign_keys = ON` (else CASCADE does
nothing); WAL and synchronous NORMAL (faster, and reading does not block writing). `write`,
`write_many` (many rows, one transaction - after every training the station saves about 66,000
ratings rows this way) and `read`.

### `data_access/repositories.py`
The Repository pattern: one class per table group, every query with `?` (never an f-string, so
SQL injection is impossible). `RunRepository`: `start`, `add_epoch`, `finish`, `epochs`, `all`.
`RatingRepository`: `replace_all` (delete and write the whole history again after a training),
`history` (one team since 1990 - the station's chart). `PredictionRepository`: `add`,
`set_result` (fills the result of the predictions still waiting for that match), `mine` (a
user's last 50). `UserRepository`: `add`, `find`, `log_attempt`. You write
`RatingRepository.top` and `UserRepository.fails_since`.

---

## `server/` - machine B

### `server/auth.py`
`Auth` keeps the tokens in memory (token -> name, role, expiry) under a lock; `clock` can be
replaced in the tests so nobody waits 15 minutes. At the start it hashes a dummy password: an
unknown name is checked against it, so a wrong name takes as long as a wrong password (nobody can
find out which names exist). `locked` counts the failed tries of the last 15 minutes. You write
`hash_password`, `login` and `who`.

### `server/controller.py`
Every command of the protocol. `NEEDS` says which role each command needs (deploy and result:
admin). `BadField`, `error` (the shape of every error answer) and `field` (a field must be there
and have the right type - and `True` is not accepted as a number). `MatchController` loads the
server's bundle at the start (none yet is fine: "deploy one"). `login` answers with the token, or
"too many failed tries - wait 15 minutes" / "wrong name or password". `ratings` (the top 400),
`history` (my predictions), `model` (the version, K, H, how many teams, the results). `result`:
the goals must be whole numbers 0..50; under the lock the ratings learn and `save_ratings` writes
them to the bundle; then the waiting predictions get their result. You write `handle`, `predict`,
`simulate` and `deploy`.

### `server/match_server.py`
`MatchServer` loads the certificate and key into a TLS context; `slots` (a `BoundedSemaphore`)
allows 20 clients; port 0 picks a free port (the tests). `send` writes one JSON line.
`client_thread` runs for every connection: 10 s timeout, the TLS handshake, "busy" when all 20
slots are taken, and it always closes the connection. `start` opens the socket;
`serve_forever` starts one thread per client; `close` stops. You write `serve_client` (the
size limit, the 20-a-second limit, reading JSON).

---

## `controllers/` - between the windows and the rest

### `controllers/match_client.py`
The client side of the protocol. `ServerError` carries the server's error code. `MatchClient`
checks the server's certificate with `cert.pem`; `connect` opens TLS; `exchange` sends one line
and reads one; `login` keeps the token, which goes with every later message. `predict`,
`simulate`, `ratings`, `history`, `model`, `result` and `deploy` (sends model.json and meta.json
as text) are one line each; `close` closes. You write `send` (the token, one new connection when
the server closed a quiet one, an error answer -> `ServerError`).

### `controllers/client_controller.py`
`WORDS` turns an error code into words for the status bar; `message` uses it - and when the
error is "unauthorized" after a login (the token is older than 60 minutes) it forgets the client,
so the window goes back to the login form. `predict` refuses a team that is not in the list
before anything is sent; `simulate` refuses runs that are not a whole number; `sample_groups`
reads the World Cup 2022 groups as text; `ratings`, `history`, `model` and `close` pass through.
You write `login` and `parse_groups`.

### `controllers/train_controller.py`
`LiveChart` is a callback that puts every epoch on a queue - the training runs in a thread, and
Tk may only be touched from its own thread, so the window reads the queue with `after()`.
`TrainController` holds the repositories and the queue; `start` runs `train` in a thread;
`history` reads the chart's ratings; `deploy` logs in, refuses a journalist ("an admin account
is needed to deploy") and sends the bundle. You write `train`.

---

## `views/` - the windows

### `views/style.py`
The look of all windows. The colours are the lines at the top (`MAIN` pitch green, `BAD` red,
`CHART` the colours of the lines and bars) - change them to make the project yours. `fonts` makes
named fonts (`Title`, `Big`, `Bold`, `Large`) kept in `root.fonts` (otherwise Python deletes them
and Tk forgets them). `theme` sets the ttk "clam" theme in these colours, with `Accent.TButton`
for the main button of each screen and tables with coloured headings. `plain_tk` gives plain tk
widgets the same colours. `charts` sets matplotlib's colours and grid. `apply` does it all and
draws the title bar; `status_bar` adds the bottom line.

### `views/widgets.py`
`Table` is a `Treeview` with a scroll bar; `show` replaces all rows (every second row shaded).
`Chart` is a matplotlib `Figure` inside Tk; `draw` redraws it.

### `views/station.py`
The training station: three tabs - Train, Ratings over time, Runs. `status` writes the bottom
bar. `ratings_tab` and `runs_tab` build their tabs. `show_ratings` draws the chosen teams since
1990 from the training database and names the teams it has no ratings for; `show_runs` lists
every training.

### `views/train_tab.py`
`TrainTab`: K, H, the learning rate and "same K" / "K by importance"; the Train button; today's
top 10; the Deploy box. `train` checks the numbers and starts the thread; `poll` (every 200 ms)
empties the queue, draws the live loss curve, and on "done" fills the top 10 and the Runs tab;
`deploy` sends the bundle and shows the version or why it failed.

### `views/predict_tab.py`
`PredictTab`: home team, away team (lists of every team), neutral ground, Predict. `predict`
shows both Elo ratings and three bars with the chances; an error clears them and writes why.

### `views/tournament_tab.py`
`TournamentTab`: the groups (one line each, 4 teams split by commas), the number of runs,
Simulate. `sample` fills the World Cup 2022 groups; `simulate` shows every team's chance to win
it all, and how long the server needed.

### `views/client_app.py`
The journalist's window. `NOTICE` is the "not for betting" line that never goes away.
`show_login` builds the login form (server, user name, password; Enter logs in). `connect` logs
in; on success it removes the form and builds four tabs: Predict a match, Tournament, Ratings,
My predictions. `refresh` loads Ratings or My predictions when you open that tab. `status`
writes the bottom bar - and when the controller has dropped the client because the login is too
old, it removes the tabs and calls `show_login` again. `quit_app` closes the connection, then the
window.

---

## `data/`

- `results.csv` - every international match since 1872 (International Football Results by Mart
  Jürisoo, CC0). Add new matches at the end in the same format (date, home, away, goals,
  tournament, city, country, neutral) and train again.
- `worldcup_2022.json` - the 8 groups of the 2022 World Cup, for the Tournament tab and
  `evaluate.py`.

## `tests/`

60 tests, `python -m pytest -q`. `conftest.py` makes everything the tests need without the real
data: `fake_league` (30 years of matches between 8 coloured teams of known strength - Red is the
strongest), `cfg` (the settings, with every file in a temporary folder), `bundle_dir` (a trained
bundle of the fake league) and `cert` (a certificate made once). Each test file checks one part;
[`04_build/`](../04_build/README.md) says which stage turns which test green.
