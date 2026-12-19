# Every file of MatchPredict

Made by `tools/make_files_map.py` from the code itself - so it is always up to date.
**given** = it is complete in `starter/`, read it and understand it (you will be asked about it).
**you - stage N** = it is empty in `starter/`; the step-by-step help is in [`06_solve/`](../06_solve/README.md).
The ready-made parts are explained in words in [`given_code.md`](given_code.md).

## The folders

| Folder | Files | What is in it |
|---|---|---|
| `./` | 11 | the programs you run, the settings, the one-time tools |
| `controllers/` | 4 | between the windows and the rest: the windows call only these |
| `data_access/` | 3 | the database: one class per table, SQL only here |
| `ml/` | 13 | the machine learning: data, features, models, training, measuring |
| `server/` | 4 | the TLS server: sockets, threads, the commands, logins and keys |
| `tests/` | 11 | the automatic tests (pytest) |
| `views/` | 8 | the windows (Tkinter): they show things and call a controller, nothing more |

## `./`

### `add_result.py` (20 lines) - given

Machine A or the admin: send a new result, the ratings on the server learn from it. python add_result.py ADMIN_NAME HOME AWAY HOME_GOALS AWAY_GOALS [neutral]

### `add_user.py` (19 lines) - given

Machine B: add a user. python add_user.py NAME [journalist|admin] The password is typed (not shown) and only its scrypt hash is stored.

### `analyse.py` (60 lines) - given

Stage 1: look at the data before any model. python analyse.py -> reports/analysis.md

### `config.py` (50 lines) - given

All the settings of MatchPredict in one place.

### `deploy.py` (18 lines) - given

Machine A: send bundles/current to the server. python deploy.py ADMIN_NAME [server-ip]

### `evaluate.py` (96 lines) - given

Stages 4-5: choose K and H, compare with the baselines, open the test years ONCE, calibration, and time the simulation. python evaluate.py (about 2 minutes) -> reports/results.md

### `make_cert.py` (20 lines) - given

Make the server's self-signed certificate once: python make_cert.py [server-ip]

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `make_cert` | function | given | [explained here](given_code.md#make_certpy) |

### `run_client.py` (6 lines) - given

The journalist's application. python run_client.py

### `run_server.py` (24 lines) - given

Machine B: the prediction server. python run_server.py [server-ip]

### `run_station.py` (7 lines) - given

Machine A: the training station. python run_station.py

### `train.py` (22 lines) - given

Machine A without the window: train with K, H and lr, save the run and the bundle. python train.py [K] [H] (default 40 100 - what evaluate.py chose)

## `controllers/`

### `controllers/__init__.py` (0 lines) - given

-

### `controllers/client_controller.py` (66 lines) - **you write parts of it**

Between the journalist's windows and the server. The windows never open sockets.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `ClientController` | class | given | [explained here](given_code.md#controllersclient_controllerpy) |
| `ClientController.__init__` | constructor | given | [explained here](given_code.md#controllersclient_controllerpy) |
| `ClientController.message` | function | given | [explained here](given_code.md#controllersclient_controllerpy) |
| `ClientController.login` | function | **you - stage 7** | Both name and password typed (else bad_field). Make the client, log in, remember it and the sorted team names from ratings(). Return the role. |
| `ClientController.predict` | function | given | [explained here](given_code.md#controllersclient_controllerpy) |
| `ClientController.parse_groups` | function | **you - stage 7** | One group per line, 4 teams split by commas. |
| `ClientController.simulate` | function | given | [explained here](given_code.md#controllersclient_controllerpy) |
| `ClientController.sample_groups` | function | given | [explained here](given_code.md#controllersclient_controllerpy) |
| `ClientController.ratings` | function | given | [explained here](given_code.md#controllersclient_controllerpy) |
| `ClientController.history` | function | given | [explained here](given_code.md#controllersclient_controllerpy) |
| `ClientController.model` | function | given | [explained here](given_code.md#controllersclient_controllerpy) |
| `ClientController.close` | function | given | [explained here](given_code.md#controllersclient_controllerpy) |

### `controllers/match_client.py` (85 lines) - **you write parts of it**

The client side of the protocol: TLS, one JSON line out, one line back. Reconnects once if the server closed an idle connection.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `ServerError` | class | given | [explained here](given_code.md#controllersmatch_clientpy) |
| `ServerError.__init__` | constructor | given | [explained here](given_code.md#controllersmatch_clientpy) |
| `MatchClient` | class | given | [explained here](given_code.md#controllersmatch_clientpy) |
| `MatchClient.__init__` | constructor | given | [explained here](given_code.md#controllersmatch_clientpy) |
| `MatchClient.connect` | function | given | [explained here](given_code.md#controllersmatch_clientpy) |
| `MatchClient.exchange` | function | given | [explained here](given_code.md#controllersmatch_clientpy) |
| `MatchClient.send` | function | **you - stage 6b** | Add the token. Send the line and read the answer; if the connection was closed (an empty answer or an OSError), close and try ONE more time. Still nothing -> ServerError("offline"). ok false -> ServerError(code, message). |
| `MatchClient.login` | function | given | [explained here](given_code.md#controllersmatch_clientpy) |
| `MatchClient.predict` | function | given | [explained here](given_code.md#controllersmatch_clientpy) |
| `MatchClient.simulate` | function | given | [explained here](given_code.md#controllersmatch_clientpy) |
| `MatchClient.ratings` | function | given | [explained here](given_code.md#controllersmatch_clientpy) |
| `MatchClient.history` | function | given | [explained here](given_code.md#controllersmatch_clientpy) |
| `MatchClient.model` | function | given | [explained here](given_code.md#controllersmatch_clientpy) |
| `MatchClient.result` | function | given | [explained here](given_code.md#controllersmatch_clientpy) |
| `MatchClient.deploy` | function | given | [explained here](given_code.md#controllersmatch_clientpy) |
| `MatchClient.close` | function | given | [explained here](given_code.md#controllersmatch_clientpy) |

### `controllers/train_controller.py` (60 lines) - **you write parts of it**

The training station: train in a thread, send epochs to the window through a queue, deploy.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `LiveChart` | class | given | Puts every epoch on a queue; the window reads it with after() - Tk is not thread safe. |
| `LiveChart.__init__` | constructor | given | [explained here](given_code.md#controllerstrain_controllerpy) |
| `LiveChart.on_epoch_end` | function | given | [explained here](given_code.md#controllerstrain_controllerpy) |
| `TrainController` | class | given | [explained here](given_code.md#controllerstrain_controllerpy) |
| `TrainController.__init__` | constructor | given | [explained here](given_code.md#controllerstrain_controllerpy) |
| `TrainController.start` | function | given | [explained here](given_code.md#controllerstrain_controllerpy) |
| `TrainController.train` | function | **you - stage 7** | Load the data once. Start a run in the database; a HistoryLogger that saves every epoch and a LiveChart. train_model with a history list; finish the run with the validation log loss; store the ratings from 1990; save the bundle; put ("done", ...) on the queue. Any error -> ("error", text) on the queue. |
| `TrainController.history` | function | given | [explained here](given_code.md#controllerstrain_controllerpy) |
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

### `data_access/repositories.py` (83 lines) - **you write parts of it**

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
| `RatingRepository` | class | given | [explained here](given_code.md#data_accessrepositoriespy) |
| `RatingRepository.__init__` | constructor | given | [explained here](given_code.md#data_accessrepositoriespy) |
| `RatingRepository.replace_all` | function | given | [explained here](given_code.md#data_accessrepositoriespy) |
| `RatingRepository.top` | function | **you - stage 6a** | One query: every team's rating on its LAST date (a subquery with MAX(date)), the best first, LIMIT n. |
| `RatingRepository.history` | function | given | [explained here](given_code.md#data_accessrepositoriespy) |
| `PredictionRepository` | class | given | [explained here](given_code.md#data_accessrepositoriespy) |
| `PredictionRepository.__init__` | constructor | given | [explained here](given_code.md#data_accessrepositoriespy) |
| `PredictionRepository.add` | function | given | [explained here](given_code.md#data_accessrepositoriespy) |
| `PredictionRepository.set_result` | function | given | The match was played: fill the result of the predictions still waiting for it. |
| `PredictionRepository.mine` | function | given | [explained here](given_code.md#data_accessrepositoriespy) |
| `UserRepository` | class | given | [explained here](given_code.md#data_accessrepositoriespy) |
| `UserRepository.__init__` | constructor | given | [explained here](given_code.md#data_accessrepositoriespy) |
| `UserRepository.add` | function | given | [explained here](given_code.md#data_accessrepositoriespy) |
| `UserRepository.find` | function | given | [explained here](given_code.md#data_accessrepositoriespy) |
| `UserRepository.log_attempt` | function | given | [explained here](given_code.md#data_accessrepositoriespy) |
| `UserRepository.fails_since` | function | **you - stage 6a** | Failed tries after the last success, newer than `since`. |

## `ml/`

### `ml/__init__.py` (0 lines) - given

-

### `ml/bundle.py` (69 lines) - **you write parts of it**

The model bundle: model.json (ratings, W, b, K, H) and meta.json with its sha256. JSON, never pickle.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `BundleError` | class | given | [explained here](given_code.md#mlbundlepy) |
| `sha` | function | given | [explained here](given_code.md#mlbundlepy) |
| `save_bundle` | function | **you - stage 6a** | version = cfg.MODEL_VERSION + the time ("-%Y%m%d-%H%M%S"), new for every training. model.json = version, K, H, start, importance, W, b, the ratings (2 decimals) and the continents. meta.json = version, time, results and the sha256 of model.json. |
| `load_bundle` | function | **you - stage 6a** | Both files must exist; the sha256 of model.json must equal meta's; every needed key must be there; W is 2 x 3, b has 3, ratings is a non-empty dict. Any problem -> BundleError. |
| `save_ratings` | function | given | New results moved the ratings: write them into the server's bundle, so a restart keeps them. |
| `unpack` | function | given | Write a bundle that came over the network to a NEW folder and check it there. |

### `ml/callbacks.py` (43 lines) - **you write parts of it**

Observers called after every epoch. The training loop does not know what they do.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `Callback` | class | given | [explained here](given_code.md#mlcallbackspy) |
| `Callback.on_epoch_end` | function | given | [explained here](given_code.md#mlcallbackspy) |
| `HistoryLogger` | class | given | [explained here](given_code.md#mlcallbackspy) |
| `HistoryLogger.__init__` | constructor | given | [explained here](given_code.md#mlcallbackspy) |
| `HistoryLogger.on_epoch_end` | function | given | [explained here](given_code.md#mlcallbackspy) |
| `EarlyStopping` | class | given | Stop when the validation loss has not improved for `patience` epochs, and keep the best weights. |
| `EarlyStopping.__init__` | constructor | given | [explained here](given_code.md#mlcallbackspy) |
| `EarlyStopping.on_epoch_end` | function | **you - stage 3** | A val_loss lower than best - min_delta: remember it, its epoch and a copy of the weights; wait = 0. Otherwise wait + 1, and stop when wait reaches patience. |
| `EarlyStopping.restore` | function | given | [explained here](given_code.md#mlcallbackspy) |

### `ml/charts.py` (61 lines) - given

Pictures for the reports. Figure without pyplot, so no window opens.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `save` | function | given | [explained here](given_code.md#mlchartspy) |
| `learning_curve` | function | given | [explained here](given_code.md#mlchartspy) |
| `calibration` | function | given | [explained here](given_code.md#mlchartspy) |
| `ratings_over_time` | function | given | history: team -> list of (date, rating). |
| `grid` | function | given | [explained here](given_code.md#mlchartspy) |
| `table` | function | given | A markdown table. |

### `ml/elo.py` (58 lines) - **you write parts of it**

Elo ratings. The update R += K (S - E) is one step of gradient descent on the logistic loss.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `expected` | function | **you - stage 2** | The expected score of the home team when it is d points stronger. |
| `score` | function | given | [explained here](given_code.md#mlelopy) |
| `EloRater` | class | given | [explained here](given_code.md#mlelopy) |
| `EloRater.__init__` | constructor | given | [explained here](given_code.md#mlelopy) |
| `EloRater.rating` | function | given | [explained here](given_code.md#mlelopy) |
| `EloRater.diff` | function | **you - stage 2** | rating(home) - rating(away) + H, and + 0 on a neutral ground. |
| `EloRater.k_of` | function | **you - stage 2** | No importance table -> K. With one -> K * importance[kind(tournament)]. |
| `EloRater.update` | function | **you - stage 2** | Rate one played match. Returns d from BEFORE the result was known. |
| `EloRater.run` | function | **you - stage 2** | All the matches in time order. d[i] uses only the matches before match i. |
| `EloRater.top` | function | given | [explained here](given_code.md#mlelopy) |
| `logistic_loss` | function | **you - stage 2** | The loss whose gradient step is the Elo update (s = 1, 0.5 or 0). |

### `ml/evaluator.py` (38 lines) - **you write parts of it**

How good are the probabilities? Log loss (the main score), Brier, accuracy and calibration.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `log_loss` | function | **you - stage 4** | The mean of -ln p[row, true class] (+1e-12). |
| `brier` | function | **you - stage 4** | The mean over rows of the sum of (p - onehot) squared. |
| `accuracy` | function | given | [explained here](given_code.md#mlevaluatorpy) |
| `calibration` | function | **you - stage 4** | Cut the predictions into bins by p(home). In a calibrated model, predicted = actual. |
| `report` | function | given | [explained here](given_code.md#mlevaluatorpy) |
| `by_group` | function | **you - stage 4** | The same scores for every group (a continent, friendly / tournament ...). |

### `ml/matches.py` (89 lines) - **you write parts of it**

Read the matches, check them, merge old names, and find every team's continent.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `DataError` | class | given | [explained here](given_code.md#mlmatchespy) |
| `Match` | class | given | [explained here](given_code.md#mlmatchespy) |
| `Match.year` | function | given | [explained here](given_code.md#mlmatchespy) |
| `Match.outcome` | function | **you - stage 1** | 0 = home win, 1 = draw, 2 = away win. |
| `load_matches` | function | **you - stage 1** | Refuse a header that is not the 9 columns (DataError). For every line: the goals must be whole numbers, not negative; old names go through renames; a team cannot play itself; the date has 10 characters. A bad line -> "line N: why". Sort the good matches by date (Elo must see them in time order). Return (matches, errors). |
| `kind` | function | **you - stage 1** | The importance group of a match: World Cup, continental, qualification, friendly, other. |
| `continents` | function | **you - stage 1** | A team's continent = the continent of the regional tournaments it played most. |
| `split_years` | function | **you - stage 1** | Row numbers of train, validation and test - by year, never at random. |

### `ml/models.py` (62 lines) - **you write parts of it**

Three ways to turn a rating gap d into (home, draw, away) - the same interface for all (Strategy).

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `OutcomeModel` | class | given | [explained here](given_code.md#mlmodelspy) |
| `OutcomeModel.fit` | function | given | [explained here](given_code.md#mlmodelspy) |
| `OutcomeModel.predict_proba` | function | given | [explained here](given_code.md#mlmodelspy) |
| `FrequencyModel` | class | given | Always the shares of the training years - it knows nothing about the teams. |
| `FrequencyModel.fit` | function | **you - stage 4** | shares = how often each outcome happened in y (np.bincount / n). |
| `FrequencyModel.predict_proba` | function | given | [explained here](given_code.md#mlmodelspy) |
| `EloDrawModel` | class | given | Elo for home against away, and a fixed share of draws. |
| `EloDrawModel.fit` | function | given | [explained here](given_code.md#mlmodelspy) |
| `EloDrawModel.predict_proba` | function | **you - stage 4** | draw = the training share of draws. Every row: [E (1 - draw), draw, (1 - E)(1 - draw)] with E = expected(d). |
| `EloSoftmaxModel` | class | given | Elo gap -> softmax, trained with gradient descent and early stopping. |
| `EloSoftmaxModel.__init__` | constructor | given | [explained here](given_code.md#mlmodelspy) |
| `EloSoftmaxModel.fit` | function | given | [explained here](given_code.md#mlmodelspy) |
| `EloSoftmaxModel.predict_proba` | function | given | [explained here](given_code.md#mlmodelspy) |

### `ml/pipeline.py` (37 lines) - given

The training station's steps in one place, used by train.py, evaluate.py and the window.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `Data` | class | given | [explained here](given_code.md#mlpipelinepy) |
| `Data.__init__` | constructor | given | [explained here](given_code.md#mlpipelinepy) |
| `importance_of` | function | given | [explained here](given_code.md#mlpipelinepy) |
| `train_model` | function | given | Elo over ALL the matches in time order, then softmax on the training years. |
| `all_models` | function | given | The two baselines and our model, fitted on the training years. |

### `ml/predictor.py` (46 lines) - **you write parts of it**

Machine B: probabilities for a match, and new results that move the ratings.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `UnknownTeam` | class | given | [explained here](given_code.md#mlpredictorpy) |
| `Predictor` | class | given | [explained here](given_code.md#mlpredictorpy) |
| `Predictor.__init__` | constructor | given | [explained here](given_code.md#mlpredictorpy) |
| `Predictor.check` | function | given | [explained here](given_code.md#mlpredictorpy) |
| `Predictor.probabilities` | function | **you - stage 6a** | Both teams must be known (check). d = diff(home, away, neutral) -> the network's 3 probabilities as floats. |
| `Predictor.predict` | function | given | [explained here](given_code.md#mlpredictorpy) |
| `Predictor.add_result` | function | **you - stage 6a** | A new match was played: the ratings learn from it (W and b only change in training). |
| `Predictor.top` | function | given | [explained here](given_code.md#mlpredictorpy) |

### `ml/simulator.py` (91 lines) - **you write parts of it**

Monte Carlo: play a whole tournament thousands of times with the model's probabilities.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `Stage` | class | given | Template Method: every stage makes fixtures, plays them, and says who goes on. |
| `Stage.play` | function | given | [explained here](given_code.md#mlsimulatorpy) |
| `Stage.fixtures` | function | given | [explained here](given_code.md#mlsimulatorpy) |
| `Stage.advance` | function | given | [explained here](given_code.md#mlsimulatorpy) |
| `GroupStage` | class | given | Every group plays everyone once: 3 points a win, 1 a draw; the top 2 go on. |
| `GroupStage.__init__` | constructor | given | [explained here](given_code.md#mlsimulatorpy) |
| `GroupStage.fixtures` | function | **you - stage 5** | Every pair in every group plays once. |
| `GroupStage.advance` | function | **you - stage 5** | 3 points a win, 1 a draw. Sort every group by points (a tie is decided by rng.random()). Then, for every 2 groups A and B: winner A, second B, winner B, second A. |
| `KnockoutStage` | class | given | Pairs in order: 1 vs 2, 3 vs 4 ... A draw goes to penalties: 50 / 50. |
| `KnockoutStage.fixtures` | function | given | [explained here](given_code.md#mlsimulatorpy) |
| `KnockoutStage.advance` | function | **you - stage 5** | The home team goes on if it won, otherwise the away team (draws were already decided in play). |
| `check_groups` | function | **you - stage 5** | 2, 4, 8 or 16 groups of 4 different team names. |
| `TournamentSimulator` | class | given | [explained here](given_code.md#mlsimulatorpy) |
| `TournamentSimulator.__init__` | constructor | given | [explained here](given_code.md#mlsimulatorpy) |
| `TournamentSimulator.play` | function | **you - stage 5** | Keep the cumulative probabilities of every pair in a cache. Pick the outcome with one random number. In a knockout a draw is 50 / 50. |
| `TournamentSimulator.run` | function | **you - stage 5** | runs times: the group stage, then knockout rounds until one team is left; count the winners. Return every team's share, the biggest first. |

### `ml/softmax.py` (57 lines) - **you write parts of it**

Softmax regression trained with gradient descent: forward, loss, backward, step.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `features` | function | **you - stage 3** | The input of the classifier: the rating gap, and its size (close games end in draws more). |
| `softmax` | function | **you - stage 3** | Subtract the row maximum first (so exp never overflows), exp, divide by the row sum. |
| `SoftmaxGD` | class | given | [explained here](given_code.md#mlsoftmaxpy) |
| `SoftmaxGD.__init__` | constructor | given | [explained here](given_code.md#mlsoftmaxpy) |
| `SoftmaxGD.forward` | function | given | [explained here](given_code.md#mlsoftmaxpy) |
| `SoftmaxGD.loss` | function | **you - stage 3** | The mean of -ln p[true class] (+1e-12 inside the log). |
| `SoftmaxGD.backward` | function | **you - stage 3** | g = p - onehot(y), divided by n. dW = Z.T @ g, db = the column sums of g. |
| `SoftmaxGD.step` | function | **you - stage 3** | W -= lr * dW, b -= lr * db. |
| `SoftmaxGD.fit` | function | **you - stage 3** | Every epoch: one step on the whole training set, then logs = train_loss and val_loss; give them to every callback; stop when one says stop. At the end let the callbacks that can `restore` do it. |
| `SoftmaxGD.get_weights` | function | given | [explained here](given_code.md#mlsoftmaxpy) |
| `SoftmaxGD.set_weights` | function | given | [explained here](given_code.md#mlsoftmaxpy) |

### `ml/tuning.py` (31 lines) - **you write parts of it**

Choose K, H (and importance by match kind), then the learning rate - all on the validation years.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `gaps` | function | given | [explained here](given_code.md#mltuningpy) |
| `val_loss` | function | given | [explained here](given_code.md#mltuningpy) |
| `grid_elo` | function | **you - stage 4** | For "same K" (no table) and "K by importance" (cfg.IMPORTANCE), every K and every H: the gaps, then the validation log loss of a softmax trained on them. Return (the best row, all rows). |
| `grid_lr` | function | given | [explained here](given_code.md#mltuningpy) |

## `server/`

### `server/__init__.py` (0 lines) - given

-

### `server/auth.py` (49 lines) - **you write parts of it**

Passwords (scrypt with a salt), the lock after 5 failed tries, and login tokens.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `hash_password` | function | **you - stage 6a** | A new random salt (16 bytes as hex) unless one is given; hashlib.scrypt(n=2**14, r=8, p=1). Return (salt, hex digest). |
| `Auth` | class | given | [explained here](given_code.md#serverauthpy) |
| `Auth.__init__` | constructor | given | [explained here](given_code.md#serverauthpy) |
| `Auth.locked` | function | given | [explained here](given_code.md#serverauthpy) |
| `Auth.login` | function | **you - stage 6a** | Return (token, role), or (None, reason). |
| `Auth.who` | function | **you - stage 6a** | (username, role) for a valid token, else None. An old token is removed. |

### `server/controller.py` (117 lines) - **you write parts of it**

Every command of the protocol. Each one gets a dict and returns a dict.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `BadField` | class | given | [explained here](given_code.md#servercontrollerpy) |
| `error` | function | given | [explained here](given_code.md#servercontrollerpy) |
| `field` | function | given | [explained here](given_code.md#servercontrollerpy) |
| `MatchController` | class | given | [explained here](given_code.md#servercontrollerpy) |
| `MatchController.__init__` | constructor | given | [explained here](given_code.md#servercontrollerpy) |
| `MatchController.handle` | function | **you - stage 6b** | Unknown command -> bad_request. "login" goes to login. Otherwise: who = auth.who(token), none -> unauthorized; an admin command from a journalist -> unauthorized; no model and not deploy -> no_model. Run the command; BadField / UnknownTeam / ValueError / BundleError -> bad_field. |
| `MatchController.login` | function | given | [explained here](given_code.md#servercontrollerpy) |
| `MatchController.predict` | function | **you - stage 6b** | home and away are strings, not the same team, neutral is a bool. Predict, save it in the predictions table, return the answer. |
| `MatchController.simulate` | function | **you - stage 6b** | groups is a list, runs a whole number 1..MAX_SIM_RUNS; check_groups; every team known. Run the simulator with neutral probabilities. Return the chances and the seconds. |
| `MatchController.ratings` | function | given | [explained here](given_code.md#servercontrollerpy) |
| `MatchController.history` | function | given | [explained here](given_code.md#servercontrollerpy) |
| `MatchController.model` | function | given | [explained here](given_code.md#servercontrollerpy) |
| `MatchController.result` | function | given | [explained here](given_code.md#servercontrollerpy) |
| `MatchController.deploy` | function | **you - stage 6b** | Unpack the two texts into a NEW folder (unpack checks the hash). Good -> swap the folder and the predictor under the lock. Bad -> the old model stays. |

### `server/match_server.py` (75 lines) - **you write parts of it**

The server on machine B: TCP + TLS, one thread per client, one JSON line per message (8 KB at most).

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `MatchServer` | class | given | [explained here](given_code.md#servermatch_serverpy) |
| `MatchServer.__init__` | constructor | given | [explained here](given_code.md#servermatch_serverpy) |
| `MatchServer.send` | function | given | [explained here](given_code.md#servermatch_serverpy) |
| `MatchServer.serve_client` | function | **you - stage 6b** | Read line by line (8 KB, or 2 MB for a logged-in admin). Too long -> too_large and close. More than MAX_PER_SECOND messages in one second -> slow_down. Not JSON -> bad_request and close. Otherwise send controller.handle(msg, session). |
| `MatchServer.client_thread` | function | given | [explained here](given_code.md#servermatch_serverpy) |
| `MatchServer.start` | function | given | [explained here](given_code.md#servermatch_serverpy) |
| `MatchServer.serve_forever` | function | given | [explained here](given_code.md#servermatch_serverpy) |
| `MatchServer.close` | function | given | [explained here](given_code.md#servermatch_serverpy) |

## `views/`

### `views/__init__.py` (0 lines) - given

-

### `views/client_app.py` (83 lines) - given

The journalist's application: log in, then four tabs. The notice at the bottom never goes away.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `ClientApp` | class | given | [explained here](given_code.md#viewsclient_apppy) |
| `ClientApp.__init__` | constructor | given | [explained here](given_code.md#viewsclient_apppy) |
| `ClientApp.show_login` | function | given | [explained here](given_code.md#viewsclient_apppy) |
| `ClientApp.status` | function | given | [explained here](given_code.md#viewsclient_apppy) |
| `ClientApp.connect` | function | given | [explained here](given_code.md#viewsclient_apppy) |
| `ClientApp.refresh` | function | given | [explained here](given_code.md#viewsclient_apppy) |
| `ClientApp.quit_app` | function | given | [explained here](given_code.md#viewsclient_apppy) |

### `views/predict_tab.py` (53 lines) - given

Choose two teams and the ground, see three probabilities and the ratings behind them.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `PredictTab` | class | given | [explained here](given_code.md#viewspredict_tabpy) |
| `PredictTab.__init__` | constructor | given | [explained here](given_code.md#viewspredict_tabpy) |
| `PredictTab.predict` | function | given | [explained here](given_code.md#viewspredict_tabpy) |

### `views/station.py` (71 lines) - given

Machine A: the training station window. Three tabs.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `Station` | class | given | [explained here](given_code.md#viewsstationpy) |
| `Station.__init__` | constructor | given | [explained here](given_code.md#viewsstationpy) |
| `Station.status` | function | given | [explained here](given_code.md#viewsstationpy) |
| `Station.ratings_tab` | function | given | [explained here](given_code.md#viewsstationpy) |
| `Station.runs_tab` | function | given | [explained here](given_code.md#viewsstationpy) |
| `Station.show_ratings` | function | given | [explained here](given_code.md#viewsstationpy) |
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

### `views/tournament_tab.py` (43 lines) - given

Groups of 4 (one per line), the number of runs, and every team's chance to win it all.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `TournamentTab` | class | given | [explained here](given_code.md#viewstournament_tabpy) |
| `TournamentTab.__init__` | constructor | given | [explained here](given_code.md#viewstournament_tabpy) |
| `TournamentTab.sample` | function | given | [explained here](given_code.md#viewstournament_tabpy) |
| `TournamentTab.simulate` | function | given | [explained here](given_code.md#viewstournament_tabpy) |

### `views/train_tab.py` (83 lines) - given

The Train tab: settings, the live loss curve, today's top 10, and deploy.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `TrainTab` | class | given | [explained here](given_code.md#viewstrain_tabpy) |
| `TrainTab.__init__` | constructor | given | [explained here](given_code.md#viewstrain_tabpy) |
| `TrainTab.train` | function | given | [explained here](given_code.md#viewstrain_tabpy) |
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
| `tests/test_bundle_predictor.py` | 5 | - |
| `tests/test_controllers_layers.py` | 7 | - |
| `tests/test_elo.py` | 8 | - |
| `tests/test_matches.py` | 6 | - |
| `tests/test_models_evaluator.py` | 7 | - |
| `tests/test_repositories_auth.py` | 7 | - |
| `tests/test_server.py` | 8 | - |
| `tests/test_simulator.py` | 7 | - |
| `tests/test_softmax.py` | 5 | - |
