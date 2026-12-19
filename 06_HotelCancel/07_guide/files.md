# Every file of HotelCancel

Made by `tools/make_files_map.py` from the code itself - so it is always up to date.
**given** = it is complete in `starter/`, read it and understand it (you will be asked about it).
**you - stage N** = it is empty in `starter/`; the step-by-step help is in [`06_solve/`](../06_solve/README.md).
The ready-made parts are explained in words in [`given_code.md`](given_code.md).

## The folders

| Folder | Files | What is in it |
|---|---|---|
| `./` | 8 | the programs you run, the settings, the one-time tools |
| `controllers/` | 3 | between the windows and the rest: the windows call only these |
| `data_access/` | 3 | the database: one class per table, SQL only here |
| `ml/` | 13 | the machine learning: data, features, models, training, measuring |
| `server/` | 6 | the TLS server: sockets, threads, the commands, logins and keys |
| `tests/` | 18 | the automatic tests (pytest) |
| `views/` | 8 | the windows (Tkinter): they show things and call a controller, nothing more |

## `./`

### `add_user.py` (19 lines) - given

Add a user: python add_user.py dana reception (asks for the password - it never goes on the command line)

### `config.py` (22 lines) - given

Paths and settings used by the whole project.

### `deploy.py` (19 lines) - given

Admin: tell the running server to use another bundle. python deploy.py v2 [server-ip] The folder must already be in bundles/ on the server's computer. Asks for the admin's name and password.

### `download_data.py` (12 lines) - given

Download the 119,390 bookings (Antonio et al. 2019, CC BY 4.0).

### `run_client.py` (9 lines) - given

Reception computer: python run_client.py [server-ip]

### `run_server.py` (28 lines) - given

Machine B: python run_server.py bundles/v1 [server-ip]

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `main` | function | given | [explained here](given_code.md#run_serverpy) |

### `run_trainer.py` (7 lines) - given

Machine A: the training station.

### `train.py` (44 lines) - given

Train from the command line: python train.py mlp (or logistic, or compare)

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `next_version` | function | given | [explained here](given_code.md#trainpy) |
| `main` | function | given | [explained here](given_code.md#trainpy) |

## `controllers/`

### `controllers/__init__.py` (0 lines) - given

-

### `controllers/reservations_controller.py` (72 lines) - **you write parts of it**

Reception side: talks to the server over TLS.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `ServerError` | class | given | [explained here](given_code.md#controllersreservations_controllerpy) |
| `ReservationsController` | class | given | [explained here](given_code.md#controllersreservations_controllerpy) |
| `ReservationsController.__init__` | constructor | given | [explained here](given_code.md#controllersreservations_controllerpy) |
| `ReservationsController.connect` | function | given | [explained here](given_code.md#controllersreservations_controllerpy) |
| `ReservationsController.exchange` | function | given | [explained here](given_code.md#controllersreservations_controllerpy) |
| `ReservationsController.send` | function | **you - stage 6b** | Connect if needed and exchange one JSON line. The server closes a quiet connection: an empty answer or an OSError -> close and try ONE more time (connect() logs in again by itself). Still nothing -> ServerError("cannot reach the server"); not ok -> ServerError("code: message"). |
| `ReservationsController.login` | function | given | [explained here](given_code.md#controllersreservations_controllerpy) |
| `ReservationsController.score` | function | given | [explained here](given_code.md#controllersreservations_controllerpy) |
| `ReservationsController.day` | function | given | [explained here](given_code.md#controllersreservations_controllerpy) |
| `ReservationsController.export_csv` | function | given | [explained here](given_code.md#controllersreservations_controllerpy) |
| `ReservationsController.close` | function | given | [explained here](given_code.md#controllersreservations_controllerpy) |

### `controllers/train_controller.py` (66 lines) - given

Training station: runs the training in a thread and keeps the results.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `QueueCallback` | class | given | Sends every epoch to the screen through a queue (tkinter is not thread safe). |
| `QueueCallback.__init__` | constructor | given | [explained here](given_code.md#controllerstrain_controllerpy) |
| `QueueCallback.on_epoch_end` | function | given | [explained here](given_code.md#controllerstrain_controllerpy) |
| `TrainController` | class | given | [explained here](given_code.md#controllerstrain_controllerpy) |
| `TrainController.__init__` | constructor | given | [explained here](given_code.md#controllerstrain_controllerpy) |
| `TrainController.leak_check` | function | given | [explained here](given_code.md#controllerstrain_controllerpy) |
| `TrainController.compare` | function | given | [explained here](given_code.md#controllerstrain_controllerpy) |
| `TrainController.start` | function | given | [explained here](given_code.md#controllerstrain_controllerpy) |
| `TrainController.export` | function | given | [explained here](given_code.md#controllerstrain_controllerpy) |

## `data_access/`

### `data_access/__init__.py` (0 lines) - given

-

### `data_access/db.py` (14 lines) - given

Open the SQLite file and create the tables.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `connect` | function | given | [explained here](given_code.md#data_accessdbpy) |

### `data_access/repositories.py` (65 lines) - **you write parts of it**

All the SQL of the project is here. Always with ? parameters.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `UserRepository` | class | given | [explained here](given_code.md#data_accessrepositoriespy) |
| `UserRepository.__init__` | constructor | given | [explained here](given_code.md#data_accessrepositoriespy) |
| `UserRepository.add` | function | **you - stage 6a** | INSERT a user with a password hash and a role. Always use ? parameters. |
| `UserRepository.get` | function | **you - stage 6a** | Return the user row with this name, or None. |
| `UserRepository.set_fails` | function | **you - stage 6a** | Save the number of wrong tries and the time the account is locked until. |
| `BookingRepository` | class | given | [explained here](given_code.md#data_accessrepositoriespy) |
| `BookingRepository.__init__` | constructor | given | [explained here](given_code.md#data_accessrepositoriespy) |
| `BookingRepository.add` | function | **you - stage 6a** | Save a scored booking: ref, arrival, lead time, nights (weekend + week), segment, deposit, the risk and who entered it. Return the new id. |
| `BookingRepository.by_date` | function | **you - stage 6a** | All bookings of one arrival day as dicts, highest risk first. |
| `BookingRepository.forecast` | function | **you - stage 6a** | Return (number of bookings, sum of their risks) for a day. The sum of the risks is the expected number of cancellations. |
| `RunRepository` | class | given | [explained here](given_code.md#data_accessrepositoriespy) |
| `RunRepository.__init__` | constructor | given | [explained here](given_code.md#data_accessrepositoriespy) |
| `RunRepository.add` | function | **you - stage 6a** | Save a training run and one row for each of its epochs, in one transaction. Return the run id. |
| `RunRepository.all` | function | **you - stage 6a** | All runs as dicts, newest first. |

## `ml/`

### `ml/__init__.py` (0 lines) - given

-

### `ml/bundle.py` (55 lines) - **you write parts of it**

Save the model, the encoder and the threshold together, with a sha256 checksum.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `BundleError` | class | given | [explained here](given_code.md#mlbundlepy) |
| `Bundle` | class | given | [explained here](given_code.md#mlbundlepy) |
| `Bundle.__init__` | constructor | given | [explained here](given_code.md#mlbundlepy) |
| `Bundle.sha256` | function | **you - stage 6a** | The SHA-256 of model.npz and encoder.json together (read the bytes of both files in this order). |
| `Bundle.save` | function | **you - stage 6a** | Write model.npz (np.savez of the weights), encoder.json (kind, hidden, threshold, info and the encoder dict) and bundle.sha256. No pickle: it can run code. |
| `Bundle.load` | function | **you - stage 6a** | Read bundle.sha256 and compare it to the real hash. Raise BundleError if a file is missing or the hash is different. Otherwise build the encoder and the model again and return the Bundle. |

### `ml/callbacks.py` (37 lines) - **you write parts of it**

Callbacks watch the training without changing the training loop.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `Callback` | class | given | [explained here](given_code.md#mlcallbackspy) |
| `Callback.on_epoch_end` | function | given | Called after every epoch with the numbers of that epoch. |
| `EarlyStopping` | class | given | [explained here](given_code.md#mlcallbackspy) |
| `EarlyStopping.__init__` | constructor | given | [explained here](given_code.md#mlcallbackspy) |
| `EarlyStopping.on_epoch_end` | function | **you - stage 4** | If the monitored number (validation AUC) is the best so far, remember it, the epoch and a copy of the weights. If there was no new best for `patience` epochs, set trainer.stop = True. |
| `EarlyStopping.restore` | function | **you - stage 4** | Put the best weights back into the model (if there are any). |
| `HistoryLogger` | class | given | [explained here](given_code.md#mlcallbackspy) |
| `HistoryLogger.__init__` | constructor | given | [explained here](given_code.md#mlcallbackspy) |
| `HistoryLogger.on_epoch_end` | function | **you - stage 4** | Add the numbers of the epoch, with the epoch number, to self.history. |

### `ml/compare.py` (33 lines) - given

Two checks from the proposal: random split vs. time split, and each hotel alone.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `by_hotel` | function | given | AUC and cancel rate of every hotel on its own. |
| `logistic_score` | function | given | [explained here](given_code.md#mlcomparepy) |
| `random_vs_time` | function | given | The same logistic model measured with a random split and with the split by time. |

### `ml/dataset.py` (17 lines) - **you write parts of it**

Load the bookings file.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `load_bookings` | function | **you - stage 1** | Read the CSV with pandas. Return two things: the table without the column is_canceled, and is_canceled as a numpy array of ints (0 = kept, 1 = cancelled). |
| `year_month` | function | **you - stage 1** | Every booking has a year (2016) and a month name ("March"). Turn them into one number, year*100 + month number (201603), so dates can be compared with < and >. Use the MONTHS list. |

### `ml/encoder.py` (79 lines) - **you write parts of it**

Turn bookings into numbers: log, rare values to "other", one-hot, scaling.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `Encoder` | class | given | [explained here](given_code.md#mlencoderpy) |
| `Encoder.__init__` | constructor | given | [explained here](given_code.md#mlencoderpy) |
| `Encoder.clean` | function | **you - stage 2** | Copy the table. Agent numbers become text ("9", and "0" when empty). Empty categories become "none". For country and agent: if fit() already ran, every value that is not in self.values becomes "other". |
| `Encoder.fit` | function | **you - stage 2** | Learn everything from the TRAIN table only: for every category the list of its values (country and agent: values with fewer than min_count bookings become "other" first), then the mean and the std of every column of raw_matrix(). A std of 0 becomes 1. |
| `Encoder.raw_matrix` | function | **you - stage 2** | Build the numbers before scaling: log(1 + x) of the NUMBERS columns (empty = 0, negative = 0), then one 0/1 column for every value of every category (one-hot). Return one numpy matrix. |
| `Encoder.transform` | function | **you - stage 2** | Accept a table or one booking (a dict). Clean it, build raw_matrix and scale with the TRAIN mean and std: (x - mean) / std. |
| `Encoder.feature_names` | function | **you - stage 2** | The name of every column of the matrix, in the same order: the NUMBERS names, then "category=value" for every one-hot column. |
| `Encoder.to_dict` | function | **you - stage 2** | Everything the server needs, as a dict that json can save (numpy arrays become lists). |
| `Encoder.from_dict` | function | **you - stage 2** | The opposite of to_dict: build an Encoder from the dict. |

### `ml/evaluator.py` (45 lines) - **you write parts of it**

AUC, F1 and the money cost of a threshold.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `auc` | function | **you - stage 3** | The chance that a random cancelled booking gets a higher score than a random kept one. Use ranks: give every score its rank (ties get the average rank), then AUC = (sum of the ranks of the positives - n1(n1+1)/2) / (n1 * n0). Return 0.5 if one class is missing. |
| `confusion` | function | **you - stage 3** | With threshold t a booking is "will cancel" when p >= t. Count and return (TP, FP, FN, TN). |
| `metrics` | function | **you - stage 3** | From the confusion counts: accuracy, precision, recall and F1 (0 when dividing by zero), plus auc. Return a dict. |
| `cost` | function | **you - stage 5** | Money lost with threshold t: every missed cancellation (FN) is an empty room (room_price), every false alarm (FP) is a guest without a room (compensation). |
| `best_threshold` | function | **you - stage 5** | Try t = 0.01, 0.02 ... 0.99. Return the t with the smallest cost and the whole table of (t, cost). |

### `ml/explainer.py` (66 lines) - **you write parts of it**

Give the three main reasons for a booking's risk, in hotel words.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `describe` | function | **you - stage 5** | Turn a feature name into hotel words with NUMBER_WORDS and CATEGORY_WORDS: "lead_time" -> "booked 210 days ahead", a 0 uses the first text ("no special requests"), "deposit_type=Non Refund" -> "deposit: Non Refund", agent "0" -> "no travel agent", country "other" -> "guest from a less common country". |
| `Explainer` | class | given | [explained here](given_code.md#mlexplainerpy) |
| `Explainer.__init__` | constructor | given | [explained here](given_code.md#mlexplainerpy) |
| `Explainer.contributions` | function | **you - stage 5** | For every feature that is not 0: set it to 0 (the average booking) and see how much the risk changes. The change is that feature's contribution. |
| `Explainer.reasons` | function | **you - stage 5** | The k features that move the risk the most, with + (up) or - (down). |

### `ml/leak_check.py` (32 lines) - **you write parts of it**

Find columns that give away the answer.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `LeakCheck` | class | given | [explained here](given_code.md#mlleak_checkpy) |
| `LeakCheck.__init__` | constructor | given | [explained here](given_code.md#mlleak_checkpy) |
| `LeakCheck.column_score` | function | **you - stage 1** | Accuracy of guessing the usual answer for each value of one column. |
| `LeakCheck.scores` | function | **you - stage 1** | Run column_score on every column. Return a list of (column, score) pairs, best score first. |
| `LeakCheck.scan` | function | **you - stage 1** | Return only the pairs from scores() whose score is above self.limit (0.98). These columns must be checked by hand: are they known when the booking is made? |
| `drop_leaks` | function | **you - stage 1** | Remove the AFTER_BOOKING columns (only the ones the table really has). They are written after the booking, so using them is cheating. |

### `ml/models.py` (88 lines) - **you write parts of it**

Logistic regression and a small neural network, written with numpy only.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `sigmoid` | function | **you - stage 3** | 1 / (1 + e^-z). Clip z to [-30, 30] first so exp() never overflows. |
| `Model` | class | given | [explained here](given_code.md#mlmodelspy) |
| `Model.forward` | function | given | Return P(cancel) for every row. |
| `Model.backward` | function | given | Compute the gradients of the loss. |
| `Model.step` | function | **you - stage 3** | Gradient descent: for every name in self.params do  param = param - lr * gradient. The gradients are in self.grads (backward() fills it). |
| `Model.predict_proba` | function | given | [explained here](given_code.md#mlmodelspy) |
| `Model.loss` | function | **you - stage 3** | Cross-entropy (mean of -[y log p + (1-y) log(1-p)], clip p away from 0 and 1) plus the L2 penalty lam/2 * sum of the squares of the weights in self.weights. |
| `Model.get_params` | function | **you - stage 3** | Return a dict {name: numpy array copy} for every name in self.params. |
| `Model.set_params` | function | **you - stage 3** | Put the arrays of the dict back into the model. |
| `LogisticGD` | class | given | [explained here](given_code.md#mlmodelspy) |
| `LogisticGD.__init__` | constructor | given | [explained here](given_code.md#mlmodelspy) |
| `LogisticGD.forward` | function | **you - stage 3** | p = sigmoid(X @ w + b). |
| `LogisticGD.backward` | function | **you - stage 3** | e = (p - y) / N. Then the gradient of w is X.T @ e + lam * w and the gradient of b is the sum of e. Save them in self.grads. |
| `MLP` | class | given | [explained here](given_code.md#mlmodelspy) |
| `MLP.__init__` | constructor | given | [explained here](given_code.md#mlmodelspy) |
| `MLP.forward` | function | **you - stage 4** | Hidden layer h = ReLU(X @ W1 + b1) (keep h in self.h for backward), output p = sigmoid(h @ w2 + b2). |
| `MLP.backward` | function | **you - stage 4** | e = (p - y) / N. Output layer: gradient of w2 = h.T @ e (+ lam*w2), of b2 = sum of e. Back into the hidden layer: dh = outer(e, w2) * (h > 0). Then gradient of W1 = X.T @ dh (+ lam*W1), of b1 = sum of dh over the rows. |
| `make_model` | function | **you - stage 4** | Return a LogisticGD when kind is "logistic", otherwise an MLP with the given hidden size. |

### `ml/pipeline.py` (44 lines) - **you write parts of it**

The whole training run: leaks, time split, encoder, model, threshold.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `simple_rule` | function | **you - stage 5** | Baseline: non-refundable deposit or booked more than 100 days ahead. |
| `prepare` | function | **you - stage 5** | Load the file, drop the leaks, split by time and fit an Encoder on the train part only. Return the encoder and the three (table, y) parts. |
| `train_run` | function | **you - stage 5** | The whole run: prepare, transform the three parts, make the model, train it with EarlyStopping and HistoryLogger (plus the callbacks you got), choose the threshold by cost on validation, measure on test. Return a Bundle and a dict of results. |

### `ml/time_split.py` (30 lines) - **you write parts of it**

Split the bookings by arrival date: past for training, future for testing.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `TimeSplit` | class | given | [explained here](given_code.md#mltime_splitpy) |
| `TimeSplit.__init__` | constructor | given | [explained here](given_code.md#mltime_splitpy) |
| `TimeSplit.indexes` | function | **you - stage 2** | Return three numpy arrays of row numbers: train = arrival before January 2017, validation = January to March 2017, test = April 2017 and later. Use year_month(). |
| `TimeSplit.split` | function | **you - stage 2** | Use indexes() and return [(train_table, train_y), (val_table, val_y), (test_table, test_y)]. Reset the index of every table so it starts at 0. |
| `random_indexes` | function | **you - stage 2** | Only to compare with the time split: 70/15/15 at random. |

### `ml/trainer.py` (38 lines) - **you write parts of it**

Mini-batch gradient descent with callbacks.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `Trainer` | class | given | [explained here](given_code.md#mltrainerpy) |
| `Trainer.__init__` | constructor | given | [explained here](given_code.md#mltrainerpy) |
| `Trainer.run_epoch` | function | **you - stage 3** | One pass over the data in a random order, batch by batch: backward() on the batch, then step(lr). |
| `Trainer.fit` | function | **you - stage 3** | For every epoch: run_epoch, then compute train_loss, val_loss, val_auc and val_f1, and give them to every callback. Stop when a callback sets self.stop. At the end let every callback that has restore() put the best weights back. |

## `server/`

### `server/__init__.py` (0 lines) - given

-

### `server/auth.py` (37 lines) - **you write parts of it**

Passwords with bcrypt, and a lock after too many wrong tries.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `hash_password` | function | **you - stage 6a** | bcrypt hash of the password (with a new salt), as text. |
| `Auth` | class | given | [explained here](given_code.md#serverauthpy) |
| `Auth.__init__` | constructor | given | [explained here](given_code.md#serverauthpy) |
| `Auth.login` | function | **you - stage 6a** | Return the user row, or None. |

### `server/controller.py` (81 lines) - **you write parts of it**

Turn one request into one answer. No sockets here.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `error` | function | **you - stage 6b** | The answer for a problem: {"ok": False, "error": code, "message": text}. |
| `BookingController` | class | given | [explained here](given_code.md#servercontrollerpy) |
| `BookingController.__init__` | constructor | given | [explained here](given_code.md#servercontrollerpy) |
| `BookingController.deploy` | function | **you - stage 6b** | Load a bundle. If it fails, answer bad_request and KEEP the old bundle. If it works, use it and make a new Explainer. |
| `BookingController.handle` | function | **you - stage 6b** | Look at cmd: login is open to everyone, all the rest needs a logged-in session, deploy needs the admin role and a plain folder name (letters, digits, - and _) that is looked for inside bundles/ - a path is invalid_field. Unknown cmd -> bad_request. |
| `BookingController.login` | function | **you - stage 6b** | Check the name and password with Auth. Remember the user in the session. |
| `BookingController.booking` | function | **you - stage 6b** | no_model if nothing is deployed. Check the fields (invalid_field), transform, predict, save the booking, and answer with the risk, the reasons and the flag (risk >= threshold). |
| `BookingController.date` | function | **you - stage 6b** | The forecast and the list of bookings for one day. |

### `server/fields.py` (43 lines) - **you write parts of it**

Check a booking that comes from the network before it reaches the model.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `check_booking` | function | **you - stage 6b** | Return a clean booking dict, or raise ValueError with the bad field. |

### `server/make_cert.py` (20 lines) - given

Make a self-signed certificate for the server (run once). Needs the openssl program.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `make_cert` | function | given | [explained here](given_code.md#servermake_certpy) |

### `server/server.py` (87 lines) - **you write parts of it**

TLS socket server: one JSON line in, one JSON line out.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `BookingServer` | class | given | [explained here](given_code.md#serverserverpy) |
| `BookingServer.__init__` | constructor | given | [explained here](given_code.md#serverserverpy) |
| `BookingServer.read_line` | function | **you - stage 6b** | Read one line, but never more than max_line + 1 bytes. If it is longer than max_line answer too_large. |
| `BookingServer.answer` | function | **you - stage 6b** | Parse the JSON line (bad JSON -> bad_request) and give it to the controller. |
| `BookingServer.client` | function | **you - stage 6b** | One client: set the 10 s timeout, then read a line, answer it, again and again, until the client leaves. A too-large line gets an error and the connection is closed. |
| `BookingServer.welcome` | function | given | The TLS handshake and a free place - in the client's own thread, so a slow client blocks nobody. |
| `BookingServer.start` | function | given | [explained here](given_code.md#serverserverpy) |
| `BookingServer.serve_forever` | function | given | [explained here](given_code.md#serverserverpy) |
| `BookingServer.close` | function | given | [explained here](given_code.md#serverserverpy) |

## `views/`

### `views/__init__.py` (0 lines) - given

-

### `views/booking_tab.py` (103 lines) - given

Tab 1: type a booking and get its risk and three reasons.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `add_fields` | function | given | [explained here](given_code.md#viewsbooking_tabpy) |
| `BookingTab` | class | given | [explained here](given_code.md#viewsbooking_tabpy) |
| `BookingTab.__init__` | constructor | given | [explained here](given_code.md#viewsbooking_tabpy) |
| `BookingTab.toggle` | function | given | [explained here](given_code.md#viewsbooking_tabpy) |
| `BookingTab.booking` | function | given | [explained here](given_code.md#viewsbooking_tabpy) |
| `BookingTab.submit` | function | given | [explained here](given_code.md#viewsbooking_tabpy) |
| `BookingTab.show` | function | given | [explained here](given_code.md#viewsbooking_tabpy) |
| `BookingTab.show_error` | function | given | [explained here](given_code.md#viewsbooking_tabpy) |

### `views/date_tab.py` (44 lines) - given

Tab 2: all bookings of one arrival day and the expected cancellations.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `DateTab` | class | given | [explained here](given_code.md#viewsdate_tabpy) |
| `DateTab.__init__` | constructor | given | [explained here](given_code.md#viewsdate_tabpy) |
| `DateTab.show` | function | given | [explained here](given_code.md#viewsdate_tabpy) |
| `DateTab.export` | function | given | [explained here](given_code.md#viewsdate_tabpy) |

### `views/login_view.py` (28 lines) - given

Login window of the reception app.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `LoginView` | class | given | [explained here](given_code.md#viewslogin_viewpy) |
| `LoginView.__init__` | constructor | given | [explained here](given_code.md#viewslogin_viewpy) |
| `LoginView.submit` | function | given | [explained here](given_code.md#viewslogin_viewpy) |
| `LoginView.show_error` | function | given | [explained here](given_code.md#viewslogin_viewpy) |

### `views/reservations_app.py` (69 lines) - given

Reception computer: login, then the booking tab and the date tab.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `ReservationsApp` | class | given | [explained here](given_code.md#viewsreservations_apppy) |
| `ReservationsApp.__init__` | constructor | given | [explained here](given_code.md#viewsreservations_apppy) |
| `ReservationsApp.call` | function | given | [explained here](given_code.md#viewsreservations_apppy) |
| `ReservationsApp.login` | function | given | [explained here](given_code.md#viewsreservations_apppy) |
| `ReservationsApp.score` | function | given | [explained here](given_code.md#viewsreservations_apppy) |
| `ReservationsApp.load_day` | function | given | [explained here](given_code.md#viewsreservations_apppy) |
| `ReservationsApp.export` | function | given | [explained here](given_code.md#viewsreservations_apppy) |
| `ReservationsApp.quit_app` | function | given | [explained here](given_code.md#viewsreservations_apppy) |

### `views/style.py` (84 lines) - given

The look of all the windows in one place: colours, fonts, the ttk theme and the charts.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `fonts` | function | given | [explained here](given_code.md#viewsstylepy) |
| `theme` | function | given | [explained here](given_code.md#viewsstylepy) |
| `plain_tk` | function | given | Plain tk widgets (Entry, Text, Label...) do not use the ttk theme - give them the same colours. |
| `charts` | function | given | [explained here](given_code.md#viewsstylepy) |
| `apply` | function | given | Call once, right after the window is made: theme, fonts and the coloured header on top. |
| `status_bar` | function | given | [explained here](given_code.md#viewsstylepy) |

### `views/train_view.py` (112 lines) - given

Machine A: the training station screen.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `TrainView` | class | given | [explained here](given_code.md#viewstrain_viewpy) |
| `TrainView.__init__` | constructor | given | [explained here](given_code.md#viewstrain_viewpy) |
| `TrainView.write` | function | given | [explained here](given_code.md#viewstrain_viewpy) |
| `TrainView.leak_check` | function | given | [explained here](given_code.md#viewstrain_viewpy) |
| `TrainView.compare` | function | given | [explained here](given_code.md#viewstrain_viewpy) |
| `TrainView.train` | function | given | [explained here](given_code.md#viewstrain_viewpy) |
| `TrainView.poll` | function | given | [explained here](given_code.md#viewstrain_viewpy) |
| `TrainView.finished` | function | given | [explained here](given_code.md#viewstrain_viewpy) |
| `TrainView.export` | function | given | [explained here](given_code.md#viewstrain_viewpy) |

### `views/widgets.py` (57 lines) - given

Small widgets shared by the screens.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `LiveChart` | class | given | Loss and validation AUC, redrawn after every epoch. |
| `LiveChart.__init__` | constructor | given | [explained here](given_code.md#viewswidgetspy) |
| `LiveChart.clear` | function | given | [explained here](given_code.md#viewswidgetspy) |
| `LiveChart.add` | function | given | [explained here](given_code.md#viewswidgetspy) |
| `LiveChart.draw` | function | given | [explained here](given_code.md#viewswidgetspy) |
| `labeled_entry` | function | given | [explained here](given_code.md#viewswidgetspy) |
| `labeled_combo` | function | given | [explained here](given_code.md#viewswidgetspy) |

## The tests

| File | Tests | What it checks |
|---|---|---|
| `tests/__init__.py` | 0 | - |
| `tests/conftest.py` | 0 | - |
| `tests/helpers.py` | 0 | - |
| `tests/test_auth.py` | 3 | - |
| `tests/test_bundle.py` | 3 | - |
| `tests/test_cost.py` | 2 | - |
| `tests/test_encoder.py` | 3 | - |
| `tests/test_explainer.py` | 3 | - |
| `tests/test_fields.py` | 3 | - |
| `tests/test_layers.py` | 1 | - |
| `tests/test_leak.py` | 4 | - |
| `tests/test_logistic.py` | 4 | - |
| `tests/test_metrics.py` | 2 | - |
| `tests/test_mlp.py` | 4 | - |
| `tests/test_pipeline.py` | 2 | - |
| `tests/test_repositories.py` | 2 | - |
| `tests/test_server.py` | 7 | - |
| `tests/test_time_split.py` | 3 | - |
