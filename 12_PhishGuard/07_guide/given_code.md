# The ready-made code, explained

`starter/` has every file of the project. The important functions are empty and you write them
stage by stage ([`06_solve/`](../06_solve/README.md) explains each one). **Everything else is
given** - and it is still your project: the examiner can point at any line and ask "what does
this do?". This page explains all of it, file by file.

The full list of files and functions, with who writes what: [`files.md`](files.md).

## How the parts talk to each other

```
 training (machine A)                   server (machine B)                      the user
 train.py / tune.py / evaluate.py       run_server.py                           run_app.py
   ml/pipeline.train_all                  SocketServer (server/socket_server.py)  App, ScanView, HistoryView,
     |                                      | one thread per client               StatsView (views/)
   Bundle.save -> bundle/                 Commands (server/commands.py)               |
     |                                      |  check_key, Predictor (ml/)          AppController (controllers/)
   deploy.py ----- TLS + admin key ---->  deploy: from_files, save, swap              |
                                            |                                      ScanClient
   phishguard_training.db                   |   <--- TLS, one JSON line each way ----+
   (training_runs, run_metrics,           phishguard_server.db
    dataset_urls)                         (scans, features_log, access_keys)
```

"Machine A" and "machine B" are **programs**, each with its own database file. On one computer
you run them in separate terminals - this is how the project is checked. A second computer is
optional.

The rule behind the folders (MVC + layers): a screen (`views/`) only shows things and calls the
controller; the controller talks to the server; only `data/` writes SQL; only `server/` listens
on a socket; `ml/` knows nothing about any of them. `tests/test_security.py` checks the most
important parts: only the server and the client open sockets, `ml/` and `data/` never import
tkinter or pickle, and no file ever opens the scanned address.

---

## The programs you run (the project folder)

### `config.py`
Every setting in one place: the data, the bundle folder, the two databases, the certificate;
`CODE_VERSION` (a bundle made for another version of the code is refused); `SEED`; `MAX_URL`
2048. The logistic regression (`LR` 0.1, `REG` 0.001 - chosen with `tune.py`; `EPOCHS`,
`BATCH`, `PATIENCE_STOP` 10, `PATIENCE_LR` 5) and the random forest (`N_TREES` 100, no depth
limit). `PRECISION_FLOOR` 0.90 (the threshold rule). The server: `HOST`, `PORT` 5070,
`MAX_REQUEST` 64 KB, 20 clients, 30 s timeout, and `DEPLOY_FROM` - a deploy is accepted only
from these addresses (the training station).

### `train.py`
Machine A, about 4 seconds. `main` calls `train_all`, saves the split of every URL to the
training database and prints how many domains train and test share (must be 0), the logistic
regression's epochs and the best one, both models' thresholds and validation results. It writes
both runs, saves `bundle/` and `last_run.json` (the run ids and the forest's threshold, for
`evaluate.py`).

### `tune.py`
About 45 seconds: the grid of the proposal with 5-fold cross-validation grouped by domain, on
the training and validation parts only; it prints every setting and the best of each model.

### `evaluate.py`
The final measurement - run it **once**, at the end. It loads the bundle, trains the forest
again (same seed, so the same forest), opens the test part (1,524 URLs from domains never seen
in training), writes the test results to the two runs and prints each against the `TARGETS`
with OK or MISSED. Last it checks our logistic regression against scikit-learn's: the accuracy
at 0.5 must differ by less than 0.01.

### `run_server.py`
Machine B: `python run_server.py [listen-ip]`. Without a certificate it stops and says to run
`make_cert.py`. It loads `bundle/` into a `Predictor` if there is one ("no model loaded ... send
one with deploy.py" if not), builds the repositories and `Commands` and starts the
`SocketServer`. An IP is only for two computers.

### `run_app.py`
The user's window: `python run_app.py [server-ip]` builds the `ScanClient`, the `AppController`
and the `App`.

### `deploy.py`
`python deploy.py [server-ip]`: loads `bundle/` ("no bundle to send ... run train.py first" if
there is none), asks for the admin key (not shown) and sends the bundle. Prints the version the
server now uses, or "deploy failed: bad_key: ...".

### `add_key.py`
Machine B: `python add_key.py NAME [client|admin]` makes a random key and prints it **once** -
the database keeps only its sha256. A name that already has a key is refused.

### `make_cert.py`
Runs `openssl` once to make `cert.pem` (public, every client checks the server with it) and
`key.pem` (secret, stays on the server). The certificate is for 127.0.0.1 and localhost, or the
IP you give. On Windows openssl comes with Git.

---

## `phishguard/models.py` - the domain objects
`PhishGuardError` is an error with a message a user can read (an empty or broken address).
`UrlParts` is a URL cut into its parts (scheme, userinfo, host, port, path, query, fragment,
the host's labels). `ScanResult` is the answer of one scan: the URL, the real host, the verdict,
the probability, the threshold, the version, the 3 reasons, every feature's raw value and
contribution, the time. `__post_init__` refuses a verdict that is not safe or suspicious, or a
probability outside 0..1. Both are frozen - nothing can change them later.

---

## `phishguard/ml/` - the machine learning (no windows, no sockets, no SQL)

### `phishguard/ml/parser.py`
`TWO_PART` lists the endings sold like top-level ones (co.uk, co.il ...), so `bbc.co.uk` is one
site. You write `split_once`, `is_ip`, `UrlParser.parse` (with no regex - the address is
attacker input) and `registrable_domain`.

### `phishguard/ml/dataset.py`
You write `load_urls` (11,430 rows -> 11,429), `domain_split` (70 / 15 / 15 by **domain**, so no
site is in two parts) and `shared_domains` (the check that it worked).

### `phishguard/ml/features.py`
The Template Method pattern: `Feature.value` calls `compute` and makes it a float; each feature
has a `name` and a `text` - the sentence the user sees when it raises the risk. `LURE_WORDS`,
`BRANDS`, `COMMON_TLDS`, `VOWELS`. Given: `UrlLength`, `HostLength`, `PathDepth`, `HasIpHost`,
`UsesHttps`, `HasPort`, `IsPunycode`. You write `entropy`, `NumSubdomains` and `HasAtSign`.

### `phishguard/ml/features_text.py`
The other 9 features. `TOKEN` is one simple pattern with no nested repeats (so no attacker can
make it run for minutes - no ReDoS). Given: `NumDots`, `NumHyphens`, `DigitsRatio`,
`VowelRatio`. You write `HasSuspiciousWord`, `BrandInPathNotHost`, `TldIsRare`, `CharEntropy`
and `LongestToken`.

### `phishguard/ml/extractor.py`
`FEATURES` is the list of all 18 in a fixed order - the contract between training and the
server; `FEATURE_NAMES` and `TEXTS` come from it. `FeatureExtractor.matrix` runs `extract` on
many URLs. You write `extract`.

### `phishguard/ml/scaler.py`
`Scaler` keeps the mean and std of the **training** part; `to_dict` / `from_dict` for the
bundle. You write `fit` and `transform`.

### `phishguard/ml/logistic.py`
`LogisticRegression` keeps `lr`, `reg`, a seeded random generator (the same shuffle every run),
`w` and `b`. Given: `start` (zero weights), `fit` (a fixed number of epochs - used by the tests
and `tune.py`), `contributions` (weight x value - the explainer needs it), `to_dict`,
`from_dict`. You write `sigmoid`, `predict_proba`, `loss`, `gradients`, `update` and
`train_epoch`.

### `phishguard/ml/callbacks.py`
The Observer pattern: the training loop calls every `Callback` after each epoch.
`Checkpoint.on_train_end` puts back the weights of the best epoch. You write
`Checkpoint.on_epoch_end`, `EarlyStopping.on_epoch_end` and `ReduceLR.on_epoch_end`.

### `phishguard/ml/trainer.py`
`Trainer` holds the model, the callbacks, the epochs and the batch size, `stop` (set by early
stopping) and `history` (every epoch's numbers). You write `fit`.

### `phishguard/ml/evaluator.py`
`THRESHOLDS` (0.00 to 1.00 in steps of 0.01) and `pr_curve`. You write `confusion`,
`metrics`, `auc` and `choose_threshold` (the lowest threshold whose validation precision is at
least 0.90).

### `phishguard/ml/forest.py`
`RandomForestModel` wraps scikit-learn's forest (the comparison model) behind the same `fit` /
`predict_proba` as ours - the Strategy pattern; `importances` gives what each feature was worth.
`create_model` is the Factory: a name from the settings becomes a model.

### `phishguard/ml/tuning.py`
`GRID`: 3 learning rates x 4 L2 values, and 3 forest sizes x 3 depths. `run_fold` trains one
setting on one fold and scores the fold's test part - the logistic regression for a fixed 60
epochs, because early stopping would watch the test part. `tune` runs every setting and prints
it. You write `domain_folds` and `cross_validate`.

### `phishguard/ml/pipeline.py`
`prepare` loads the URLs, splits by domain, **refuses** a split where a domain is in two parts
("the result would be a lie") and builds the feature matrix. `train_all` is machine A's job:
the scaler from the training part, the logistic regression with the three callbacks (and an
optional live one), the forest, each model's threshold and validation results, the version and
the bundle. `evaluate_test` scores both models on the test part - once.

### `phishguard/ml/explainer.py`
`sentence` turns the reasons into words ("Suspicious because ..."; "Looks legitimate, but
note: ..."). You write `reason_text` and `Explainer.explain` (the 3 features that pushed the
most).

### `phishguard/ml/bundle.py`
A bundle is `model.json` (weights and threshold), `features.json` (the 18 names in order),
`scaler.json` and `meta.json` (version, date, code version, validation results and the sha256
of the other three) - JSON, never pickle (unpickling a file can run any code in it).
`BundleError` is every reason to refuse one. `Bundle` holds the model, the scaler, the threshold
and the meta; `to_files` makes {name: text} with the hash; `save` writes the folder; `load`
reads it and calls `from_files`. You write `digest` and `from_files` (the checks).

### `phishguard/ml/predictor.py`
The Facade pattern: `Predictor` holds the bundle, the extractor and the explainer, so the
server needs one call. You write `scan`.

---

## `phishguard/data/` - the only place with SQL

### `phishguard/data/schema.sql`
Six tables. Server database: `scans` (every scanned address with the verdict, the probability,
the reasons, the time and the user's feedback; indexes on time and host), `features_log` (the 18
values and contributions of every scan; `ON DELETE CASCADE`), `access_keys` (name, sha256,
role). Training database: `training_runs`, `run_metrics` (every epoch, with the learning rate),
`dataset_urls` (every URL and the part it went to, with an index on the domain). `CHECK` refuses
wrong data in the database itself.

### `phishguard/data/database.py`
The Singleton pattern: `Database.get` gives one connection per file for the whole program (a
new one every time only for `:memory:`, the tests). `check_same_thread=False` (the server's
threads share it), rows that act like dicts, `foreign_keys = ON` (else CASCADE does nothing),
WAL, and a lock so writers take turns. `write`, `write_many`, `read`.

### `phishguard/data/repositories.py`
Every query with `?` - the URL is attacker input. `now`. `ScanRepository`: `delete_all` (the
privacy button: every scan, and their feature rows go with them), `daily_stats` (scans, flagged
and the average time per day). `RunRepository`: `add` (a run and all its epochs), `set_test`,
`compare`. `DatasetRepository`: `save_split`. `KeyRepository`: `add`, `role_of` (by the sha256
- the key is never stored). You write `ScanRepository.add`, `history`, `set_feedback`,
`wrong_features` and `DatasetRepository.leaking_domains`.

---

## `phishguard/server/` - machine B

### `phishguard/server/keys.py`
`new_key` (24 random bytes as text) and `key_hash` (its sha256).

### `phishguard/server/commands.py`
The Command pattern: one method per command. `CommandError` carries the error code.
`Commands.table` maps each `cmd` to its method; the predictor is swapped under a lock. Given:
`history` (at most 1,000), `feedback` (correct or wrong, the scan must exist), `stats` (per day,
the features behind the wrong verdicts, the model), `delete_history`. You write `check_key`
(the admin key and `DEPLOY_FROM` for deploy), `handle`, `scan` and `deploy`.

### `phishguard/server/socket_server.py`
`SocketServer` loads the certificate into a TLS context; `slots` allows 20 clients. `send` and
`error` write one JSON line. `client_thread` runs for each connection: 30 s timeout, the TLS
handshake, "busy" when all slots are taken, and it always closes. `start`, `serve_forever` (one
thread per client), `close`. You write `serve_client` (the 64 KB limit, JSON, the peer's
address for deploy).

---

## `phishguard/controllers/` - between the screens and the server

### `phishguard/controllers/scan_client.py`
`ServerError`. `ScanClient` checks the server's certificate with `cert.pem`; `connect` opens TLS;
`scan`, `history`, `feedback`, `stats`, `delete_history` and `deploy` are one line each;
`close`. You write `send` (the key, one new connection when the server closed a quiet one, an
error answer -> `ServerError`).

### `phishguard/controllers/app_controller.py`
The MVC controller. `call` runs a client call and shows any error instead of crashing. Given:
`connect` (keeps the key, shows the model and the statistics), `load_history`, `load_stats`,
`delete_history`, `export_csv` (writes the rows; the screen warns first that addresses can hold
private data). You write `scan` and `feedback`.

---

## `phishguard/views/` - the screens

### `phishguard/views/style.py`
The look of the window. The colours are the lines at the top (`MAIN` dark slate, `BAD` red for
suspicious, `GOOD` green, `CHART`) - change them to make the project yours. `fonts` makes named
fonts (`Title`, `Big`, `Bold`, `Large`) kept in `root.fonts` (otherwise Python deletes them and
Tk forgets them). `theme` sets the ttk "clam" theme in these colours, with `Accent.TButton` for
the main button of each screen and tables with coloured headings. `plain_tk` gives plain tk
widgets the same colours. `charts` sets matplotlib's colours and grid. `apply` does it all and
draws the title bar; `status_bar` adds the bottom line.

### `phishguard/views/app.py`
`App`: the access key and Connect on top, three tabs below, the status bar. `tab_changed`
loads History or Statistics when you open them. The controller calls only: `show_connected`
(or "no model on the server yet"), `show_result`, `clear_result`, `show_history`,
`show_stats`, `show_message` and `show_error` (a message box).

### `phishguard/views/scan_view.py`
`ScanView`: the address box (Enter scans), Scan, the verdict, the risk bar, the numbers, the
**real site** (the host, shown as text and never as a link), the 3 reasons, the sentence, and
the two feedback buttons. `show` fills them; `clear` empties them.

### `phishguard/views/history_view.py`
`HistoryView`: Refresh, Export CSV... (after a warning; a file that cannot be written gets a
message), Delete history (after a question), and the table - suspicious rows in red. `COLUMNS`
are the table's columns and widths. `show` fills it; `export` and `delete` are the buttons.

### `phishguard/views/stats_view.py`
`StatsView`: Refresh, the model and its validation results (or "No model on the server yet"),
a bar chart of the last 14 days (scans and suspicious), and the features behind the verdicts the
users marked wrong. `show` draws them.

---

## `data/`

`phishing_urls.csv` - 11,430 URLs, half phishing (Hannousse & Yahiouche 2021, CC BY 4.0): two
columns, `URL` and `Label` (good or bad).

## `tests/`

60 tests, `python -m pytest -q`. `conftest.py`: `small_bundle` (a logistic model trained on
2,000 real URLs - for the bundle, predictor and server tests) and `toy` (300 made-up rows).
Each test file checks one part; [`04_build/`](../04_build/README.md) says which stage turns
which test green.
