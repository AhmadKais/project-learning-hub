# The ready-made code, explained

`starter/` has every file of the project. The important functions are empty and you write them
stage by stage ([`06_solve/`](../06_solve/README.md) explains each one). **Everything else is
given** - and it is still your project: the examiner can point at any line and ask "what does
this do?". This page explains all of it, file by file.

The full list of files and functions, with who writes what: [`files.md`](files.md).

## How the parts talk to each other

```
 training (machine A)                    server (machine B)                     the user
 train.py / tune.py / evaluate.py        run_server.py                          run_app.py
   model/training.train_bundle             SocketServer (server/socket_server.py)  MainWindow, CheckTab,
     |                                       | one thread per client               TrainTab, CompareTab (view/)
   ModelBundle.save -> bundle/             Commands (server/protocol.py)              |
     |                                       |  check_key, ModelHolder -> SpamFilter  Presenter (presenter/)
   deploy.py ------ TLS + admin key ---->  deploy: from_files, save, swap             |
                                             |                                     ScanClient
   spam_training.db                          |   <--- TLS, one JSON line each way ----+
   (training_runs, metrics,                spam_server.db
    vocabulary_stats)                      (scans, feedback, access_keys)
```

The app's **Retrain** tab is machine A inside the user's window: it gets the feedback from the
server, trains on this computer, and deploys with the admin key.

"Machine A" and "machine B" are **programs**, each with its own database file. On one computer
you run them in two terminals - this is how the project is checked. A second computer is
optional.

The rule behind the folders (MVP + layers): a window (`view/`) only shows things and calls the
presenter; the presenter talks to the server or to `model/`; only `data_access/` writes SQL; only
`server/` listens on a socket. `tests/test_layers.py` checks it.

---

## The programs you run (the project folder)

### `config.yaml` and `config.py`
Every setting is in `config.yaml`: the data and stop words and the `seed`; `vocab_size` 2000 and
`ngram` 2 (single words and word pairs); the models (`main` naive_bayes, `alpha`, and the
logistic regression's `lr`, `lam`, `epochs`, `batch`, `patience`); the threshold rule
(`precision_floor` 0.98); the paths of the bundle and the two databases; the server (`host`,
`port` 5060, the certificate files, a request at most 1 MB, a text at most 100,000 characters,
20 clients, 30 s timeout, 120 requests a minute). `config.py` reads it once with `load` into
`CFG` and turns every path into an absolute one, so a program works from any folder.

### `train.py`
Machine A: `python train.py [feedback.csv]`. `main` calls `train_bundle` (both models, the
threshold, the 5-fold CV), prints the sizes, the validation and CV results, the logistic
regression's epochs and the threshold, saves `bundle/` and writes the run to the training
database. `read_feedback` reads an optional CSV of extra labelled messages (columns `text`,
`label` = spam or ham).

### `tune.py`
About 1.5 minutes: the grid search of `model/tuner.py` on the training and validation parts
(never the test part); `show` prints every trial, then the best settings to copy into
`config.yaml`.

### `evaluate.py`
The final measurement - run it **once**, at the end. It loads the bundle, takes the locked test
part (776 messages) and prints, for both models, the AUC, the confusion matrix and each of the
4 `TARGETS` (precision ≥ 0.98, recall ≥ 0.85, F1 ≥ 0.90, at most 20 false alarms per 1000 real
messages) with OK or MISSED.

### `run_server.py`
Machine B: `python run_server.py [listen-ip]`. Without a certificate it stops and says how to
make one. It builds the tokenizer, the database and the repositories, loads `bundle/` into a
`ModelHolder` if there is one ("no bundle loaded ... send one with deploy.py" if not), and
starts the `SocketServer`. An IP is only for two computers.

### `run_app.py`
The user's window: `python run_app.py [server-ip]`. It builds the window, the `ScanClient` and
the `Presenter` and hands each to the other (dependency injection).

### `deploy.py`
`python deploy.py [server-ip]`: loads `bundle/` ("no bundle to send ... run train.py first" if
there is none), asks for the admin key (not shown) and sends the bundle. Prints the version the
server now uses, or "deploy failed: bad_key: ...".

### `add_key.py`
Machine B: `python add_key.py NAME [client|admin]` makes a random key and prints it **once** -
the database keeps only its sha256. A name that already has a key is refused.

### `server/make_cert.py`
Runs `openssl` once to make `server/cert.pem` (public, every client checks the server with it)
and `server/key.pem` (secret, stays on the server). The certificate is for 127.0.0.1 and
localhost, or the IP you give. On Windows openssl comes with Git.

---

## `model/` - the machine learning (no windows, no sockets, no SQL)

### `model/data.py`
You write `load_messages` (5,574 lines, 5,171 after removing duplicates), `stratified_split`
(70 / 15 / 15 with the same share of spam in every part) and `overlap`.

### `model/email_parser.py`
The regular expressions `HEADER`, `TAG` (HTML), `URL`, `MONEY` (£5, 150p) and `PHONE` (5 digits
or more). `Message` holds the subject, the cleaned text, the raw body and three numbers measured
**before** cleaning (capital letters, HTML tags, links). You write `split_headers` and `parse`.

### `model/tokenizer.py`
`WORD` (letters, digits, apostrophes) and `REPEAT` ("soooo" -> "soo"). `load_stopwords` reads
`data/stopwords.txt`. `Tokenizer` keeps the stop words and the shortest length. You write
`words` and `tokens`.

### `model/hand_features.py`
The Template Method pattern: `Feature.value` calls `compute` and makes it a float; every feature
fills in `compute`. `LURE` is the list of trigger words. Given: `CapsRatio`, `ExclamationCount`,
`MessageLength` (log of the length), `UrlCount`. `HAND_FEATURES` lists all seven, `HAND_NAMES`
their names, `hand_vector` gives a message's seven numbers. You write `DigitRatio`,
`TriggerWordCount` and `UniqueWordRatio`.

### `model/features.py`
`FeatureEngineer` keeps the vocabulary, the IDF and the largest value of every hand feature
(to scale them to 0..1). `feature_names` (every column's name - the explainer needs them) and
`to_dict` (for the bundle) are given. You write `fit`, `tfidf_row`, `transform` and
`from_dict`.

### `model/classifier.py`
The Strategy pattern: `Classifier` is the face both models share (`fit`, `predict_proba`,
`weights`, `to_dict`), so the trainer, the comparator and the filter never ask which model they
have. `sigmoid` clips z to -30..30 so `exp` never overflows.

### `model/naive_bayes.py`
`NBClassifier` keeps `alpha` (smoothing), the class priors and the word probabilities, all as
logarithms. `to_dict` / `from_dict` save and load it. You write `fit`, `scores`,
`predict_proba` and `weights`.

### `model/logreg.py`
`LogRegClassifier` keeps the learning rate, L2 `lam`, epochs, batch size, a seeded random
generator (the same shuffle every run), `w`, `b` and `stop` (set by early stopping).
`predict_proba`, `weights`, `to_dict`, `from_dict` are given. You write `forward`, `loss`,
`backward`, `step` and `fit`.

### `model/callbacks.py`
The Observer pattern: the training loop calls every `Callback` after each epoch and does not
know what they do. `LossLogger` keeps the history (the curve); `Checkpoint.on_train_end` puts
back the weights of the best epoch; `FunctionCallback` calls any function - the Retrain tab uses
it to draw the curve live. You write `Checkpoint.on_epoch_end` and
`EarlyStopping.on_epoch_end`.

### `model/metrics.py`
`f1`, `report` (precision, recall, F1, AUC, the confusion matrix, false alarms per 1000 ham),
`pr_curve` and `roc_curve` (100 thresholds each, for the Compare tab). You write `confusion`,
`precision_recall` and `auc`.

### `model/threshold.py`
`ThresholdSelector` keeps the precision floor. You write `choose`: the threshold with the best
recall whose precision stays at 0.98 or more, on the validation part only.

### `model/comparator.py`
`METRICS`. `ModelComparator` compares the models with cross-validation; `run_fold` trains one
fold exactly like the real training (a vocabulary from that fold's training messages only, a
threshold from its own validation part) and scores its test fold. You write `stratified_folds`
and `cross_validate` (the mean and std over 5 folds).

### `model/tuner.py`
`grid` lists the trials: 4 alphas x 3 vocabulary sizes for Naive Bayes, 3 learning rates x 3 L2
values for logistic regression. `tune` runs each with 5-fold CV and keeps the best F1 of each
model; on a tie (within 0.001) it takes the smaller vocabulary or the stronger L2 - the simpler
model.

### `model/training.py`
`make_model` builds a model from the settings; `fit_model` trains it with early stopping, the
checkpoint and the logger (Naive Bayes only counts, so it gets no callbacks). `train_bundle` is
machine A's whole job: split (the test part stays locked), refuse a split where a message is in
two parts, add the feedback - but never a message that is in the validation or test part - fit
the features on the training messages only, train both models, choose each threshold, measure
on validation, the curves, the 5-fold CV, and build the `ModelBundle` with a date-and-time
version.

### `model/bundle.py`
A bundle is a folder of JSON files (`FILES`: the vocabulary, both models, the feature names,
the threshold, the metrics, the version) and `checksum.txt` - JSON, never pickle (unpickling a
file can run any code in it). `BundleError` is every reason to refuse one. `ModelBundle` holds
the features, both models, the threshold, the metrics, the version and which model is the main
one; `to_files` turns it into {name: text} with the checksum; `save` writes the folder; `load`
reads it and calls `from_files`. You write `checksum` and `from_files` (the checks).

### `model/explainer.py`
`Explainer` keeps the features, the model and every column's name. `sentence` turns the reasons
into words: "Marked as spam mainly because of: ...". You write `top_reasons` (the 5 features that
pushed this message the most).

### `model/spam_filter.py`
The Facade pattern: `SpamFilter.check(text)` hides parsing, features, the model, the threshold
and the reasons behind one call. `Verdict` is the frozen answer (verdict, probability,
threshold, model, version, the reasons, the sentence, the time in ms). You write `check`.

---

## `data_access/` - the only place with SQL

### `data_access/schema.sql`
Six tables. Server database: `scans` (every checked message - only the first 500 characters -
with the verdict, the probability, the reasons and the time; indexes on time and verdict),
`feedback` (a user said the verdict was wrong: the right label, and whether training used it),
`access_keys` (name, sha256 of the key, role). Training database: `training_runs`, `metrics`
(mean and std of every CV metric) and `vocabulary_stats` (the 50 strongest spam and ham words of
each run). `CHECK` refuses wrong data in the database itself (a probability above 1, a verdict
that is not ham or spam ...).

### `data_access/db.py`
`connect` opens the file with `check_same_thread=False` (the server's threads share it), rows
that act like dicts, `foreign_keys = ON` and WAL. `LOCK` makes the writers take turns.

### `data_access/scan_repo.py`
`ScanRepository`: `get` (one scan, or None), `count_since` (for the alert). You write `add` and
`history`.

### `data_access/feedback_repo.py`
`FeedbackRepository`: `add`, `mark_used` (after a deploy, the feedback that trained it),
`false_positives` (ham that was called spam). You write `pending` and `error_rate_last_week`.

### `data_access/key_repo.py`
`KeyRepository`: `add` and `role_of` - looked up by the sha256, so the key itself is never
stored.

### `data_access/run_repo.py`
`RunRepository` (machine A): `add` saves a run, its CV metrics and its top words in one
transaction; `top_tokens` takes the 50 strongest words for each side from Naive Bayes;
`last_metrics` reads the newest run's metrics.

---

## `server/` - machine B

### `server/keys.py`
`new_key` (24 random bytes as text) and `key_hash` (its sha256).

### `server/protocol.py`
The Command pattern: one method per command. `ProtocolError` carries the error code.
`ModelHolder` keeps the `SpamFilter` in use and swaps it under a lock, so a request never sees
half a bundle. `Commands.table` maps each `cmd` to its method; `admin_only` is deploy and
feedback_export. Given: `feedback` (the scan must exist, the label ham or spam), `history` (at
most 500, optionally only spam or ham), `model_info` (the version, the main model, the
threshold, the CV results, the false positives and the alert), `feedback_export`. You write
`check_key`, `handle`, `classify` and `deploy`.

### `server/socket_server.py`
`SocketServer` loads the certificate into a TLS context; `slots` allows 20 clients. `send` and
`error` write one JSON line; `too_fast` counts the last minute's requests. `client_thread` runs
for each connection: 30 s timeout, the TLS handshake, "busy" when all slots are taken, and it
always closes. `start`, `serve_forever` (one thread per client), `close`. You write
`serve_client`.

---

## `presenter/` - the app's logic

### `presenter/scan_client.py`
`ServerError`. `ScanClient` checks the server's certificate with `cert.pem`; `connect` opens TLS;
`classify`, `feedback`, `history`, `model_info`, `feedback_export` and `deploy` are one line
each (the admin commands take the admin key); `close`. You write `send` (the key, one new
connection when the server closed a quiet one, an error answer -> `ServerError`).

### `presenter/presenter.py`
The MVP pattern: all the app's logic, so the window has none. `call` runs a client call and
shows any error instead of crashing. Given: `on_connect` (keeps the key, shows the model, loads
the history), `on_history`, `retrain_now` (gets the feedback with the admin key and trains),
`on_retrain` (the same in a thread, the epochs through a queue), `poll` (the window calls it
every 200 ms: an epoch, an error, or done - then it compares with the model on the server),
`on_deploy` (sends the new bundle and the feedback ids, writes the run), `on_compare` (the new
bundle's metrics, or else the one in `bundle/`). You write `on_check` and `on_feedback`.

---

## `view/` - the window

### `view/style.py`
The look of the window. The colours are the lines at the top (`MAIN` indigo, `BAD` red for
spam, `GOOD` green for a real message, `CHART`) - change them to make the project yours. `fonts`
makes named fonts (`Title`, `Big`, `Bold`, `Large`) kept in `root.fonts` (otherwise Python
deletes them and Tk forgets them). `theme` sets the ttk "clam" theme in these colours, with
`Accent.TButton` for the main button of each screen and tables with coloured headings.
`plain_tk` gives plain tk widgets the same colours. `charts` sets matplotlib's colours and grid.
`apply` does it all and draws the title bar; `status_bar` adds the bottom line.

### `view/main_window.py`
`MainWindow`: the access key and Connect on top, three tabs below, the status bar. `build` makes
them once the presenter exists. The presenter calls only the `show_...` methods:
`show_connected`, `show_verdict`, `show_history`, `show_epoch`, `show_training_done`,
`show_comparison`, `show_message` (the status bar) and `show_error` (a message box).

### `view/check_tab.py`
`CheckTab`: the message box, Check, Load file... (`load_file` reads a .txt or .eml); the verdict
in big letters, a bar with P(spam), the details, the five words that decided and the sentence;
The verdict is wrong; the history with an all / spam / ham filter. `show_verdict` and
`show_history` fill them.

### `view/train_tab.py`
`TrainTab`: Retrain with feedback, Deploy to the server, the live loss curve and a log. `start`
disables the button and starts the training; `wait` asks the presenter every 200 ms;
`show_epoch` draws the curve and writes the epoch; `show_done` writes the new version and both
models' F1 next to the model now on the server; `write` adds a line to the log.

### `view/compare_tab.py`
`CompareTab`: Show comparison -> `show`: a table of the 4 `METRICS` (mean ± std on 5 folds) for
both models, the precision-recall curves, the ROC curves and the confusion matrix on the
validation part.

---

## `data/`

- `SMSSpamCollection` - 5,574 SMS messages labelled ham or spam (UCI, CC BY 4.0), one per line:
  the label, a tab, the text.
- `stopwords.txt` - common English words the tokenizer skips (i, me, my, the ...).

## `tests/`

57 tests, `python -m pytest -q`. `conftest.py`: `data` (all the messages, read once), `small`
(600 messages, 100 spam - fast), `tokenizer`, `cfg` (the settings with the bundle and both
databases in a temporary folder, a smaller vocabulary and 20 epochs). `helpers.py`:
`numeric_grad` (the gradient check: move every weight a tiny bit and see how much the loss
moves) and `toy` (a small made-up problem). Each test file checks one part;
[`04_build/`](../04_build/README.md) says which stage turns which test green.
