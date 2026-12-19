# Every file of CreditDefault

Made by `tools/make_files_map.py` from the code itself - so it is always up to date.
**given** = it is complete in `starter/`, read it and understand it (you will be asked about it).
**you - stage N** = it is empty in `starter/`; the step-by-step help is in [`06_solve/`](../06_solve/README.md).
The ready-made parts are explained in words in [`given_code.md`](given_code.md).

## The folders

| Folder | Files | What is in it |
|---|---|---|
| `./` | 14 | the programs you run, the settings, the one-time tools |
| `controllers/` | 4 | between the windows and the rest: the windows call only these |
| `data_access/` | 3 | the database: one class per table, SQL only here |
| `ml/` | 15 | the machine learning: data, features, models, training, measuring |
| `server/` | 4 | the TLS server: sockets, threads, the commands, logins and keys |
| `tests/` | 11 | the automatic tests (pytest) |
| `views/` | 8 | the windows (Tkinter): they show things and call a controller, nothing more |

## `./`

### `add_user.py` (18 lines) - given

Machine B: add a user. python add_user.py NAME [agent|manager] The password is typed (not shown) and only its bcrypt hash is stored.

### `analyse.py` (52 lines) - given

Stage 1: look at the data before any model. python analyse.py -> reports/analysis.md

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `rate_table` | function | given | [explained here](given_code.md#analysepy) |

### `check_balance.py` (47 lines) - given

Stage 4, an open question of the proposal: class weights in the loss, or only a lower threshold? python check_balance.py (about 1 minute) -> reports/balance.md

### `check_fairness.py` (31 lines) - given

Stage 5: does the model make more mistakes for one group? And what happens without sex, age and marriage in the model? python check_fairness.py -> reports/fairness.md

### `config.py` (60 lines) - given

All the settings of CreditDefault in one place.

### `deploy.py` (18 lines) - given

Machine A: send bundles/current to the server. python deploy.py MANAGER_NAME [server-ip]

### `evaluate.py` (94 lines) - given

Stages 4-5: tune both models on the validation customers, trend features or not, choose the threshold by cost, then open the test customers ONCE. python evaluate.py (about 3 minutes) -> reports/results.md

### `make_cert.py` (20 lines) - given

Make the server's self-signed certificate once: python make_cert.py [server-ip]

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `make_cert` | function | given | [explained here](given_code.md#make_certpy) |

### `make_month_file.py` (15 lines) - given

Machine A: write data/this_month.csv - the test customers WITHOUT the answer, as if they were this month's customers. Machine B scores them with score_month.py. python make_month_file.py

### `run_client.py` (6 lines) - given

The agent's application. python run_client.py

### `run_server.py` (25 lines) - given

Machine B: the scoring server. python run_server.py [server-ip]

### `run_station.py` (7 lines) - given

Machine A: the training station. python run_station.py

### `score_month.py` (27 lines) - given

Machine B, once a month: score every customer in a file with the deployed model and fill the risk list. python score_month.py [data/this_month.csv]

### `train.py` (22 lines) - given

Machine A without the window: train both models with the settings in config.py, save the runs and the bundle. python train.py

## `controllers/`

### `controllers/__init__.py` (0 lines) - given

-

### `controllers/credit_client.py` (84 lines) - **you write parts of it**

The client side of the protocol: TLS, one JSON line out, one line back. Reconnects once if the server closed an idle connection.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `ServerError` | class | given | [explained here](given_code.md#controllerscredit_clientpy) |
| `ServerError.__init__` | constructor | given | [explained here](given_code.md#controllerscredit_clientpy) |
| `CreditClient` | class | given | [explained here](given_code.md#controllerscredit_clientpy) |
| `CreditClient.__init__` | constructor | given | [explained here](given_code.md#controllerscredit_clientpy) |
| `CreditClient.connect` | function | given | [explained here](given_code.md#controllerscredit_clientpy) |
| `CreditClient.exchange` | function | given | [explained here](given_code.md#controllerscredit_clientpy) |
| `CreditClient.send` | function | **you - stage 6b** | Add the token. Send the line and read the answer; if the connection was closed (an empty answer or an OSError) close and try ONE more time. Still nothing -> ServerError("offline"). ok false -> ServerError(code, message, field). |
| `CreditClient.login` | function | given | [explained here](given_code.md#controllerscredit_clientpy) |
| `CreditClient.score` | function | given | [explained here](given_code.md#controllerscredit_clientpy) |
| `CreditClient.risk_list` | function | given | [explained here](given_code.md#controllerscredit_clientpy) |
| `CreditClient.contacted` | function | given | [explained here](given_code.md#controllerscredit_clientpy) |
| `CreditClient.export` | function | given | [explained here](given_code.md#controllerscredit_clientpy) |
| `CreditClient.model` | function | given | [explained here](given_code.md#controllerscredit_clientpy) |
| `CreditClient.deploy` | function | given | [explained here](given_code.md#controllerscredit_clientpy) |
| `CreditClient.close` | function | given | [explained here](given_code.md#controllerscredit_clientpy) |

### `controllers/desk_controller.py` (66 lines) - **you write parts of it**

Between the agent's windows and the server. The windows never open sockets.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `DeskController` | class | given | [explained here](given_code.md#controllersdesk_controllerpy) |
| `DeskController.__init__` | constructor | given | [explained here](given_code.md#controllersdesk_controllerpy) |
| `DeskController.message` | function | given | [explained here](given_code.md#controllersdesk_controllerpy) |
| `DeskController.login` | function | given | [explained here](given_code.md#controllersdesk_controllerpy) |
| `DeskController.to_customer` | function | **you - stage 7** | The form's texts -> whole numbers. A bad box is named, so the window can paint it red. |
| `DeskController.score` | function | given | [explained here](given_code.md#controllersdesk_controllerpy) |
| `DeskController.risk_list` | function | given | [explained here](given_code.md#controllersdesk_controllerpy) |
| `DeskController.contacted` | function | given | [explained here](given_code.md#controllersdesk_controllerpy) |
| `DeskController.export` | function | **you - stage 7** | Write the risk list to a CSV file on this computer. The server writes the export in its log. |
| `DeskController.model` | function | given | [explained here](given_code.md#controllersdesk_controllerpy) |
| `DeskController.close` | function | given | [explained here](given_code.md#controllersdesk_controllerpy) |

### `controllers/train_controller.py` (68 lines) - **you write parts of it**

The training station: train in a thread, send epochs to the window through a queue, deploy.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `LiveChart` | class | given | Puts every epoch on a queue; the window reads it with after() - Tk is not thread safe. |
| `LiveChart.__init__` | constructor | given | [explained here](given_code.md#controllerstrain_controllerpy) |
| `LiveChart.on_epoch_end` | function | given | [explained here](given_code.md#controllerstrain_controllerpy) |
| `TrainController` | class | given | [explained here](given_code.md#controllerstrain_controllerpy) |
| `TrainController.__init__` | constructor | given | [explained here](given_code.md#controllerstrain_controllerpy) |
| `TrainController.start` | function | given | [explained here](given_code.md#controllerstrain_controllerpy) |
| `TrainController.train` | function | **you - stage 7** | Load the data once; a run row for each model; HistoryLogger (saves epochs) and LiveChart for each; train_both; finish both runs; the validation report; save the bundle; ("done", val, main, threshold, report) on the queue. Any error -> ("error", text). |
| `TrainController.chart_data` | function | given | The ROC points of both models and the cost of every threshold - on the validation customers. |
| `TrainController.deploy` | function | given | [explained here](given_code.md#controllerstrain_controllerpy) |

## `data_access/`

### `data_access/__init__.py` (0 lines) - given

-

### `data_access/db.py` (31 lines) - given

Open the SQLite file with the settings we always want.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `Database` | class | given | [explained here](given_code.md#data_accessdbpy) |
| `Database.__init__` | constructor | given | [explained here](given_code.md#data_accessdbpy) |
| `Database.write` | function | given | [explained here](given_code.md#data_accessdbpy) |
| `Database.write_many` | function | given | Many rows in ONE transaction - one commit, not 100,000. |
| `Database.read` | function | given | [explained here](given_code.md#data_accessdbpy) |

### `data_access/repositories.py` (91 lines) - **you write parts of it**

All the SQL of the project, one class per table group (Repository).

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `RunRepository` | class | given | [explained here](given_code.md#data_accessrepositoriespy) |
| `RunRepository.__init__` | constructor | given | [explained here](given_code.md#data_accessrepositoriespy) |
| `RunRepository.start` | function | given | [explained here](given_code.md#data_accessrepositoriespy) |
| `RunRepository.add_epoch` | function | given | [explained here](given_code.md#data_accessrepositoriespy) |
| `RunRepository.finish` | function | given | [explained here](given_code.md#data_accessrepositoriespy) |
| `RunRepository.epochs` | function | given | [explained here](given_code.md#data_accessrepositoriespy) |
| `RunRepository.all` | function | given | [explained here](given_code.md#data_accessrepositoriespy) |
| `ScoreRepository` | class | given | [explained here](given_code.md#data_accessrepositoriespy) |
| `ScoreRepository.__init__` | constructor | given | [explained here](given_code.md#data_accessrepositoriespy) |
| `ScoreRepository.save_many` | function | given | rows: (customer_ref, risk, call, reasons list, model_version). A new score replaces the old one but keeps who already called the customer. |
| `ScoreRepository.risk_list` | function | **you - stage 6a** | The top part of the customers by risk, the riskiest first. |
| `ScoreRepository.mark_contacted` | function | **you - stage 6a** | Only the first agent marks it - so two agents do not call the same customer. |
| `ScoreRepository.find` | function | given | [explained here](given_code.md#data_accessrepositoriespy) |
| `ScoreRepository.count` | function | given | [explained here](given_code.md#data_accessrepositoriespy) |
| `UserRepository` | class | given | [explained here](given_code.md#data_accessrepositoriespy) |
| `UserRepository.__init__` | constructor | given | [explained here](given_code.md#data_accessrepositoriespy) |
| `UserRepository.add` | function | given | [explained here](given_code.md#data_accessrepositoriespy) |
| `UserRepository.find` | function | given | [explained here](given_code.md#data_accessrepositoriespy) |
| `UserRepository.log_attempt` | function | given | [explained here](given_code.md#data_accessrepositoriespy) |
| `UserRepository.fails_since` | function | given | Failed tries newer than `since` and after (by id) the last successful one. |
| `UserRepository.log_export` | function | given | [explained here](given_code.md#data_accessrepositoriespy) |
| `UserRepository.exports` | function | given | [explained here](given_code.md#data_accessrepositoriespy) |

## `ml/`

### `ml/__init__.py` (0 lines) - given

-

### `ml/bundle.py` (63 lines) - **you write parts of it**

The model bundle: model.json (the preprocessor, both models, the threshold) and meta.json with its sha256.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `BundleError` | class | given | [explained here](given_code.md#mlbundlepy) |
| `sha` | function | given | [explained here](given_code.md#mlbundlepy) |
| `save_bundle` | function | **you - stage 6a** | version = cfg.MODEL_VERSION + the time ("-%Y%m%d-%H%M%S"), new for every training. model.json = version, main, threshold, the preprocessor's dict and both models' parameters as lists. meta.json = version, time, results and the sha256 of model.json. |
| `load_bundle` | function | **you - stage 6a** | Both files exist; the sha256 matches; every NEEDED key is there; the logistic w and the network W1 fit the number of features; main is logistic or network; 0 < threshold < 1. Otherwise BundleError. |
| `unpack` | function | given | Write a bundle that came over the network to a NEW folder and check it there. |

### `ml/callbacks.py` (41 lines) - **you write parts of it**

Observers called after every epoch. The training loop does not know what they do.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `Callback` | class | given | [explained here](given_code.md#mlcallbackspy) |
| `Callback.on_epoch_end` | function | given | [explained here](given_code.md#mlcallbackspy) |
| `HistoryLogger` | class | given | [explained here](given_code.md#mlcallbackspy) |
| `HistoryLogger.__init__` | constructor | given | [explained here](given_code.md#mlcallbackspy) |
| `HistoryLogger.on_epoch_end` | function | given | [explained here](given_code.md#mlcallbackspy) |
| `EarlyStopping` | class | given | Stop when the validation loss has not improved for `patience` epochs; keep the best weights. |
| `EarlyStopping.__init__` | constructor | given | [explained here](given_code.md#mlcallbackspy) |
| `EarlyStopping.on_epoch_end` | function | **you - stage 4** | A val_loss lower than best - min_delta: remember it, the epoch and a copy of the weights; wait = 0. Else wait + 1; stop when wait reaches patience. |
| `EarlyStopping.restore` | function | given | [explained here](given_code.md#mlcallbackspy) |

### `ml/charts.py` (55 lines) - given

Pictures for the reports. Figure without pyplot, so no window opens.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `save` | function | given | [explained here](given_code.md#mlchartspy) |
| `roc` | function | given | curves: name -> (y, p). |
| `cost_curve` | function | given | [explained here](given_code.md#mlchartspy) |
| `learning_curves` | function | given | [explained here](given_code.md#mlchartspy) |
| `table` | function | given | A markdown table. |

### `ml/explainer.py` (44 lines) - **you write parts of it**

Three reasons for a customer's risk, from the logistic model: contribution = weight x scaled value.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `words` | function | given | A feature in the words an agent uses. high: the value is above the average customer's. |
| `Explainer` | class | given | [explained here](given_code.md#mlexplainerpy) |
| `Explainer.__init__` | constructor | given | [explained here](given_code.md#mlexplainerpy) |
| `Explainer.reasons` | function | **you - stage 5** | The k features that push the risk UP the most (a one-hot that is 0 is never a reason). |

### `ml/fairness.py` (34 lines) - **you write parts of it**

Does the model make more mistakes for one group of customers?

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `age_band` | function | given | [explained here](given_code.md#mlfairnesspy) |
| `groups_of` | function | given | Every customer's sex, age band and marital status, in words. |
| `by_group` | function | **you - stage 5** | For every group: how many, the real default rate, AUC, the share we call, and the two kinds of mistakes - payers we bother (false positive rate) and defaulters we miss (false negative rate). |
| `gap` | function | given | [explained here](given_code.md#mlfairnesspy) |

### `ml/loader.py` (60 lines) - **you write parts of it**

Read the customers file and check every row. Undocumented codes become 'other' (code 0).

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `DataError` | class | given | [explained here](given_code.md#mlloaderpy) |
| `range_of` | function | given | [explained here](given_code.md#mlloaderpy) |
| `check_customer` | function | **you - stage 1** | None if every value is a number in its range, else a message about the first bad one. |
| `clean_codes` | function | **you - stage 1** | EDUCATION 0, 4, 5, 6 and MARRIAGE 0, 3 are not explained by the dataset: all become 0 ('other'). |
| `read_customers` | function | **you - stage 1** | Return (ids, X as a float array in `fields` order, y, errors). A month file has no DEFAULT column. |

### `ml/metrics.py` (50 lines) - **you write parts of it**

AUC, the confusion counts at a threshold, precision, recall, and the ROC curve.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `auc` | function | **you - stage 3** | The chance that a random defaulter gets a higher risk than a random payer (a tie counts half). With ranks (Mann-Whitney): sort by p; equal p values share their average rank. |
| `confusion` | function | **you - stage 4** | (tp, fp, fn, tn) when every customer with p >= t is called. |
| `precision_recall` | function | **you - stage 4** | tp / (tp + fp) and tp / (tp + fn); 0 when the bottom is 0. |
| `report` | function | given | [explained here](given_code.md#mlmetricspy) |
| `roc_curve` | function | **you - stage 4** | (false positive rate, true positive rate) for every threshold, from high to low. |

### `ml/models.py` (101 lines) - **you write parts of it**

The classifiers, all with the same interface (Strategy): logistic regression and a small network written with numpy, and the baseline 'everyone pays'.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `sigmoid` | function | **you - stage 3** | 1 / (1 + e^-z), with z clipped to -30..30 so exp never overflows. |
| `Classifier` | class | given | [explained here](given_code.md#mlmodelspy) |
| `Classifier.forward` | function | given | P(default) for every row. |
| `Classifier.backward` | function | given | Fill self.grads with the gradient of the loss. |
| `Classifier.step` | function | **you - stage 3** | For every parameter: value -= lr * its gradient. |
| `Classifier.predict_proba` | function | given | [explained here](given_code.md#mlmodelspy) |
| `Classifier.loss` | function | **you - stage 3** | The mean cross-entropy (the defaulters' part times pos_weight) (p clipped to 1e-12..1-1e-12) plus lam / 2 times the sum of the squared weights. |
| `Classifier.error` | function | **you - stage 3** | dLoss/dz for every row: (p - y) / n, times pos_weight for the defaulters. |
| `Classifier.get_params` | function | given | [explained here](given_code.md#mlmodelspy) |
| `Classifier.set_params` | function | given | [explained here](given_code.md#mlmodelspy) |
| `EveryonePays` | class | given | The baseline: the same small risk for everyone - right for 77.4% of the test customers. |
| `EveryonePays.__init__` | constructor | given | [explained here](given_code.md#mlmodelspy) |
| `EveryonePays.forward` | function | given | [explained here](given_code.md#mlmodelspy) |
| `LogisticGD` | class | given | [explained here](given_code.md#mlmodelspy) |
| `LogisticGD.__init__` | constructor | given | [explained here](given_code.md#mlmodelspy) |
| `LogisticGD.forward` | function | **you - stage 3** | sigmoid(X @ w + b). |
| `LogisticGD.backward` | function | **you - stage 3** | e = self.error(p, y). grads: w = X.T @ e + lam * w, b = the sum of e. |
| `SmallMLP` | class | given | One hidden layer with ReLU, then a sigmoid. |
| `SmallMLP.__init__` | constructor | given | [explained here](given_code.md#mlmodelspy) |
| `SmallMLP.forward` | function | **you - stage 5** | h = ReLU(X @ W1 + b1) (keep h for backward); p = sigmoid(h @ w2 + b2). |
| `SmallMLP.backward` | function | **you - stage 5** | e = self.error(p, y); dh = outer(e, w2) * (h > 0). grads: W1 = X.T @ dh + lam W1, b1 = column sums of dh, w2 = h.T @ e + lam w2, b2 = sum of e. |

### `ml/pipeline.py` (37 lines) - given

The training station's steps in one place, used by train.py, evaluate.py and the window.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `Data` | class | given | [explained here](given_code.md#mlpipelinepy) |
| `Data.__init__` | constructor | given | [explained here](given_code.md#mlpipelinepy) |
| `Data.features` | function | given | Fit the preprocessor on the training customers, then turn everybody into numbers. |
| `train_both` | function | given | settings: trend, sensitive, lr, lam, hidden, net_lr. Returns everything the bundle needs. |
| `default_settings` | function | given | [explained here](given_code.md#mlpipelinepy) |

### `ml/preprocess.py` (70 lines) - **you write parts of it**

The same feature code in training and in the server: signed log, one-hot, trend, scaling.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `signed_log` | function | **you - stage 2** | sign(x) * log(1 + |x|): keeps credits (negative bills) negative and shrinks huge sums. |
| `Preprocessor` | class | given | [explained here](given_code.md#mlpreprocesspy) |
| `Preprocessor.__init__` | constructor | given | [explained here](given_code.md#mlpreprocesspy) |
| `Preprocessor.col` | function | given | [explained here](given_code.md#mlpreprocesspy) |
| `Preprocessor.raw_features` | function | **you - stage 2** | Every customer as (names, columns) before scaling. |
| `Preprocessor.fit` | function | **you - stage 2** | The mean and the std come from the training customers ONLY. |
| `Preprocessor.transform` | function | **you - stage 2** | (raw features - mean) / std. |
| `Preprocessor.to_dict` | function | given | [explained here](given_code.md#mlpreprocesspy) |
| `Preprocessor.from_dict` | function | given | [explained here](given_code.md#mlpreprocesspy) |
| `split` | function | **you - stage 2** | Shuffle the row numbers once and cut them 70 / 15 / 15. |

### `ml/scorer.py` (52 lines) - **you write parts of it**

Machine B: check a customer's 23 fields, give the risk, the level and three reasons.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `BadCustomer` | class | given | [explained here](given_code.md#mlscorerpy) |
| `BadCustomer.__init__` | constructor | given | [explained here](given_code.md#mlscorerpy) |
| `ScoringService` | class | given | [explained here](given_code.md#mlscorerpy) |
| `ScoringService.__init__` | constructor | given | [explained here](given_code.md#mlscorerpy) |
| `ScoringService.check` | function | **you - stage 6a** | Every field must be there, a whole number, and in its range. Returns the row. |
| `ScoringService.risks` | function | given | The main model's P(default) for many rows at once. |
| `ScoringService.score` | function | **you - stage 6a** | check; the main model's risk; call = risk >= threshold; three reasons. Return risk (3 decimals), call, reasons, model_version. |

### `ml/threshold.py` (32 lines) - **you write parts of it**

Choose the threshold by money, not by 0.5: every call costs, every default we missed costs more.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `ThresholdPicker` | class | given | [explained here](given_code.md#mlthresholdpy) |
| `ThresholdPicker.__init__` | constructor | given | [explained here](given_code.md#mlthresholdpy) |
| `ThresholdPicker.cost` | function | **you - stage 4** | Everyone with p >= t gets a call; every defaulter without a call is a loss. |
| `ThresholdPicker.table` | function | given | [explained here](given_code.md#mlthresholdpy) |
| `ThresholdPicker.pick` | function | **you - stage 4** | The cheapest threshold; on a tie, the higher one (fewer calls). |
| `call_everyone_cost` | function | given | [explained here](given_code.md#mlthresholdpy) |
| `call_nobody_cost` | function | given | [explained here](given_code.md#mlthresholdpy) |

### `ml/trainer.py` (24 lines) - **you write parts of it**

One training loop for both models: full batch for the logistic, mini-batches for the network.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `train` | function | **you - stage 3** | Every epoch: one step on everything (batch None) or on shuffled mini-batches. Then logs = train/val loss and AUC; give them to every callback; stop when one says stop. At the end let callbacks that can restore do it. |

### `ml/tuning.py` (38 lines) - **you write parts of it**

Choose the settings on the validation customers: lr and lambda for the logistic, hidden and lr for the network.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `fit_logistic` | function | given | [explained here](given_code.md#mltuningpy) |
| `fit_network` | function | given | [explained here](given_code.md#mltuningpy) |
| `grid_logistic` | function | **you - stage 4** | For every lr and lambda: fit_logistic, then the validation AUC. Return (the best row, all rows). |
| `grid_network` | function | given | [explained here](given_code.md#mltuningpy) |

## `server/`

### `server/__init__.py` (0 lines) - given

-

### `server/auth.py` (48 lines) - **you write parts of it**

Passwords with bcrypt, the lock after 5 failed tries, and login tokens.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `hash_password` | function | given | [explained here](given_code.md#serverauthpy) |
| `Auth` | class | given | [explained here](given_code.md#serverauthpy) |
| `Auth.__init__` | constructor | given | [explained here](given_code.md#serverauthpy) |
| `Auth.locked` | function | given | [explained here](given_code.md#serverauthpy) |
| `Auth.login` | function | **you - stage 6a** | Return (token, role), or (None, "locked") / (None, "wrong"). |
| `Auth.who` | function | **you - stage 6a** | (username, role) for a valid token, else None. An old token is removed. |

### `server/controller.py` (110 lines) - **you write parts of it**

Every command of the protocol. Each one gets a dict and returns a dict.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `BadField` | class | given | [explained here](given_code.md#servercontrollerpy) |
| `BadField.__init__` | constructor | given | [explained here](given_code.md#servercontrollerpy) |
| `error` | function | given | [explained here](given_code.md#servercontrollerpy) |
| `CreditController` | class | given | [explained here](given_code.md#servercontrollerpy) |
| `CreditController.__init__` | constructor | given | [explained here](given_code.md#servercontrollerpy) |
| `CreditController.handle` | function | **you - stage 6b** | Unknown command -> bad_request; "login" goes to login. Otherwise who = auth.who(token) (none -> unauthorized); a manager command from an agent -> unauthorized; score / model with no model -> no_model. Run the command; BadField / BadCustomer / BundleError -> invalid_field with the field name. |
| `CreditController.login` | function | given | [explained here](given_code.md#servercontrollerpy) |
| `CreditController.ref` | function | given | [explained here](given_code.md#servercontrollerpy) |
| `CreditController.score` | function | **you - stage 6b** | An optional customer_ref (C and digits only - never a name); score the customer; with a ref, save the score. Return the answer. |
| `CreditController.risk_list` | function | given | [explained here](given_code.md#servercontrollerpy) |
| `CreditController.contacted` | function | **you - stage 6b** | A required customer_ref that exists in scores; mark it. Return {"marked": True / False}. |
| `CreditController.export` | function | given | [explained here](given_code.md#servercontrollerpy) |
| `CreditController.model` | function | given | [explained here](given_code.md#servercontrollerpy) |
| `CreditController.deploy` | function | **you - stage 6b** | unpack the two texts into a NEW folder (it checks the hash). Good -> swap the folder and the service under the lock. Bad -> the old model stays. |

### `server/credit_server.py` (75 lines) - **you write parts of it**

The server on machine B: TCP + TLS, one thread per client, one JSON line per message (8 KB at most).

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `CreditServer` | class | given | [explained here](given_code.md#servercredit_serverpy) |
| `CreditServer.__init__` | constructor | given | [explained here](given_code.md#servercredit_serverpy) |
| `CreditServer.send` | function | given | [explained here](given_code.md#servercredit_serverpy) |
| `CreditServer.serve_client` | function | **you - stage 6b** | Read line by line (8 KB, or 2 MB for a logged-in manager). Too long -> too_large and close. More than MAX_PER_SECOND in one second -> slow_down. Not JSON -> bad_request and close. Otherwise send controller.handle(msg, session). |
| `CreditServer.client_thread` | function | given | [explained here](given_code.md#servercredit_serverpy) |
| `CreditServer.start` | function | given | [explained here](given_code.md#servercredit_serverpy) |
| `CreditServer.serve_forever` | function | given | [explained here](given_code.md#servercredit_serverpy) |
| `CreditServer.close` | function | given | [explained here](given_code.md#servercredit_serverpy) |

## `views/`

### `views/__init__.py` (0 lines) - given

-

### `views/customer_tab.py` (72 lines) - given

Type a customer's numbers (or load an example), and see the risk with three reasons.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `CustomerTab` | class | given | [explained here](given_code.md#viewscustomer_tabpy) |
| `CustomerTab.__init__` | constructor | given | [explained here](given_code.md#viewscustomer_tabpy) |
| `CustomerTab.example` | function | given | [explained here](given_code.md#viewscustomer_tabpy) |
| `CustomerTab.score` | function | given | [explained here](given_code.md#viewscustomer_tabpy) |

### `views/desk_app.py` (67 lines) - given

The agent's application: log in, then the risk list and the customer screen.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `DeskApp` | class | given | [explained here](given_code.md#viewsdesk_apppy) |
| `DeskApp.__init__` | constructor | given | [explained here](given_code.md#viewsdesk_apppy) |
| `DeskApp.show_login` | function | given | [explained here](given_code.md#viewsdesk_apppy) |
| `DeskApp.status` | function | given | [explained here](given_code.md#viewsdesk_apppy) |
| `DeskApp.connect` | function | given | [explained here](given_code.md#viewsdesk_apppy) |
| `DeskApp.quit_app` | function | given | [explained here](given_code.md#viewsdesk_apppy) |

### `views/risk_tab.py` (52 lines) - given

The top 10% of the customers by risk. Mark a customer as contacted, so nobody calls twice.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `RiskTab` | class | given | [explained here](given_code.md#viewsrisk_tabpy) |
| `RiskTab.__init__` | constructor | given | [explained here](given_code.md#viewsrisk_tabpy) |
| `RiskTab.refresh` | function | given | [explained here](given_code.md#viewsrisk_tabpy) |
| `RiskTab.mark` | function | given | [explained here](given_code.md#viewsrisk_tabpy) |
| `RiskTab.export` | function | given | [explained here](given_code.md#viewsrisk_tabpy) |

### `views/station.py` (60 lines) - given

Machine A: the training station window. Three tabs.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `Station` | class | given | [explained here](given_code.md#viewsstationpy) |
| `Station.__init__` | constructor | given | [explained here](given_code.md#viewsstationpy) |
| `Station.status` | function | given | [explained here](given_code.md#viewsstationpy) |
| `Station.after_training` | function | given | [explained here](given_code.md#viewsstationpy) |
| `Station.show_roc` | function | given | [explained here](given_code.md#viewsstationpy) |
| `Station.show_runs` | function | given | [explained here](given_code.md#viewsstationpy) |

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

### `views/train_tab.py` (113 lines) - given

The Train tab: settings, live loss and AUC of both models, the result, and deploy.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `TrainTab` | class | given | [explained here](given_code.md#viewstrain_tabpy) |
| `TrainTab.__init__` | constructor | given | [explained here](given_code.md#viewstrain_tabpy) |
| `TrainTab.settings` | function | given | [explained here](given_code.md#viewstrain_tabpy) |
| `TrainTab.train` | function | given | [explained here](given_code.md#viewstrain_tabpy) |
| `TrainTab.draw` | function | given | [explained here](given_code.md#viewstrain_tabpy) |
| `TrainTab.poll` | function | given | The training thread talks to us only through the queue. |
| `TrainTab.deploy` | function | given | [explained here](given_code.md#viewstrain_tabpy) |

### `views/widgets.py` (37 lines) - given

Pieces both windows use: a table, and a chart inside Tk.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `Table` | class | given | [explained here](given_code.md#viewswidgetspy) |
| `Table.__init__` | constructor | given | [explained here](given_code.md#viewswidgetspy) |
| `Table.show` | function | given | [explained here](given_code.md#viewswidgetspy) |
| `Chart` | class | given | [explained here](given_code.md#viewswidgetspy) |
| `Chart.__init__` | constructor | given | [explained here](given_code.md#viewswidgetspy) |
| `Chart.draw` | function | given | [explained here](given_code.md#viewswidgetspy) |

## The tests

| File | Tests | What it checks |
|---|---|---|
| `tests/__init__.py` | 0 | - |
| `tests/conftest.py` | 0 | - |
| `tests/test_bundle_scorer.py` | 5 | - |
| `tests/test_controllers_layers.py` | 6 | - |
| `tests/test_loader.py` | 6 | - |
| `tests/test_logistic.py` | 6 | - |
| `tests/test_network_fairness.py` | 4 | - |
| `tests/test_preprocessor.py` | 7 | - |
| `tests/test_repositories_auth.py` | 7 | - |
| `tests/test_server.py` | 8 | - |
| `tests/test_threshold_callbacks.py` | 6 | - |
