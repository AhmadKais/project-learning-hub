# The ready-made code, explained

`starter/` has every file of the project. The important functions are empty and you write them
stage by stage ([`06_solve/`](../06_solve/README.md) explains each one). **Everything else is
given** - and it is still your project: the examiner can point at any line and ask "what does
this do?". This page explains all of it, file by file.

The full list of files and functions, with who writes what: [`files.md`](files.md).

## How the parts talk to each other

```
 training (machine A)                        server (machine B)                   the lab
 import_data.py, analyse.py, evaluate.py     run_server.py                        run_client.py
 train.py, approve_wines.py                    GradeServer (server/grade_server.py)  WineApp, ClassifyView,
   ml/ (k-NN, tuning, weights, nets)             | one thread per client            ModelView, HistoryView,
     |                                         ServerController (server/controller.py) AddWineView (views/)
   save_bundle -> bundles/current                |  GradingService (ml/grading.py)        |
     |                                           |                                    AppController
   deploy.py ------ TLS + admin key ------->   deploy: check -> bundles/server            |
   approve_wines.py fetch <-- TLS + admin --   pending                                GradeClient
                                                 |   <--- TLS, one JSON line each way ----+
   winegrader_training.db                      winegrader_server.db
   (wines, folds, evaluations, weights ...)    (api_keys, gradings, pending_wines)
```

"Machine A" and "machine B" are **programs**, each with its own database file. On one computer
you run them in separate terminals - this is how the project is checked. A second computer is
optional.

The rule behind the folders (MVC + layers): a window (`views/`) only shows things and calls the
controller; the controller talks to the server; only `data_access/` writes SQL; only `server/`
listens on a socket; `ml/` knows nothing about any of them. `tests/test_controllers_layers.py`
checks the main rules: no tkinter outside the windows, no socket in `ml/`, `data_access/` or the
windows, no pickle anywhere, and SQL only with `?`.

---

## The programs you run (the project folder)

### `config.py`
Every setting in one place. The two data files, the reports folder, `BUNDLE_DIR`
(`bundles/current`, where machine A writes) and `SERVER_BUNDLE` (`bundles/server`, what machine
B loads) - two folders, so the server never reads a half-written bundle; the two databases; the
certificate. `FEATURES` - the 12 columns in their order, the contract between the machines;
`RANGES` - the allowed range of every lab value; `GRADES` (low = quality 3-5, medium = 6, high
= 7-9). `MAX_FILE`, `OUTLIER_STD` 5, `SEED`, 5 outer and 5 inner folds, `MODEL_VERSION`. The
k-NN grid (`KS` 1..31, `PS`, `ALPHAS`, `SCALINGS`, `K_PATIENCE`, `NEAR_BEST`), the weight
search (`FACTORS`, `MIN_GAIN`, `MAX_ROUNDS`), the k-d tree (`LEAF_SIZE`, `SERVER_INDEX`
"linear" - chosen by the measurement in `evaluate.py`). The softmax and the network (`HIDDEN`,
`NET_LRS`, `DROPOUTS`, `SOFTMAX_LR`, `MOMENTUM`, `BATCH`, `EPOCHS`, `NET_PATIENCE`,
`VAL_PART`). The server: `HOST`, `PORT` 5090, `DEPLOY_FROM` (a deploy is accepted only from the
training station), `MAX_LINE` 2 MB (a whole bundle), 20 clients, 20 messages a second, 30 s
timeout.

### `import_data.py`
Machine A, once: reads both UCI files into the training database (a second run is refused, so
nothing is imported twice), marks the 1,177 exact copies with `dup_of` (they never enter a
split) and prints the values further than 5 std from the mean (kept, but worth a look).

### `analyse.py`
The data chapter: `reports/analysis.md` with the grades of red and white, the copies, the mean
of every feature and its correlation with quality, and three pictures (histograms by grade, the
correlation matrix, the correlations with quality).

### `evaluate.py`
The whole honest measurement, about 3 minutes: nested cross-validation of the 7 models on the
same folds (every fold prints its k-NN and network score), all saved to the database - the
folds, every evaluation, its predictions and its learned weights. Then the k-d tree against the
linear search, the pruning curve, our k-NN against scikit-learn's, the figures, and
`reports/evaluation.md`. `CLASSIFIER` maps each run to the classifier name the database allows.
It writes `reports/last_eval.json` - the summary `train.py` puts in the bundle.

### `train.py`
The final model on all the wines, about 40 seconds: `tune_knn` chooses the scaling, p, alpha and
k; `learn_weights` learns one weight per feature (a `Checkpoint` keeps the best round); the run
and its weights go to the database; `save_bundle` writes `bundles/current` with the results of
`evaluate.py`.

### `approve_wines.py`
A wine added in the lab is learned from only after the admin approves it: `fetch [server-ip]`
takes the waiting wines from the server (admin key), `list` shows them (with a warning when its
most similar wines disagree), `approve ID ...` approves them (an id that is not waiting is
refused) - `train.py` uses them next time.

### `deploy.py`
`python deploy.py [server-ip]`: asks for the admin key (not shown) and sends `bundles/current`.
Prints the version the server now runs, or "deploy failed: ...".

### `run_server.py` and `run_client.py`
`run_server.py [server-ip]` (the IP only for two computers) stops without a certificate, builds
the repository and `ServerController` and starts the `GradeServer`. `run_client.py` builds the
`AppController` and the lab window.

### `add_key.py`
Machine B: `python add_key.py NAME [lab|admin]` makes a random key and prints it **once** - only
its sha256 is stored. A new key for a name that has one **replaces** it (the old key stops
working - use it when a key was lost).

### `make_cert.py`
Runs `openssl` once to make `cert.pem` (public, every client checks the server with it) and
`key.pem` (secret, stays on the server). The certificate is for 127.0.0.1 and localhost, or the
IP you give. On Windows openssl comes with Git.

---

## `ml/` - the machine learning (no windows, no sockets, no SQL)

### `ml/errors.py`
`WineGraderError` - a problem with a message for people; `BundleError` is one kind of it.

### `ml/loader.py`
`COLUMNS` (the 12 columns of the UCI files - a different file stops with `DataError`).
`load_both` reads red (is_red = 1) and white (0) and joins them. You write `to_grade`,
`check_row`, `read_csv`, `find_duplicates` and `outliers`.

### `ml/analysis.py`
`fig_histograms`, `fig_correlation` and `fig_bars` draw the data chapter's pictures (with
`Figure`, not `pyplot`, so no window opens). You write `correlations`.

### `ml/scaler.py`
Every scaler learns `a` and `b` from the training part and changes x to (x - a) / b.
`to_dict` saves it; `NoScaler` changes nothing (the "unscaled" k-NN); `make_scaler` and
`from_dict` build one by name. You write `StandardScaler.fit`, `transform`, `inverse` and
`MinMaxScaler.fit`.

### `ml/metrics.py`
You write `weighted_minkowski`, `powered` and `powered_matrix` - the distance, and its p-th
power (no root: the same order, less work).

### `ml/classifier.py`
`Prediction` (the grade, how sure, and the neighbours that explain it) and `Classifier` - the
face every model shares (`fit`, `predict`), the Strategy pattern.

### `ml/baselines.py`
`MajorityClassifier` always says the most common grade - the number to beat. You write
`CentroidClassifier.fit` and `predict`.

### `ml/index.py`
The Strategy pattern again: every index answers `query(v, k)` the same way, nearest first, equal
distances by row - so two indexes can be compared exactly. `NeighbourIndex.build` keeps the
data, the weights and p and counts the distance calculations (`mean_calcs`); `make` is where an
index prepares itself; `make_index` builds one by name. You write `LinearIndex.query`.

### `ml/kdtree.py`
`KDTreeIndex` builds the tree in `make` and answers `query` with a heap of the k best. You write
`split`, `push` and `search`.

### `ml/knn.py`
`KNNClassifier` keeps k, p, alpha, the feature weights and the index; `predict` grades many
wines. You write `vote`, `fit` and `explain`.

### `ml/scores.py`
`macro_f1`, `accuracy` and `summary` (everything about one fold in a dict). You write
`confusion` and `per_class`.

### `ml/folds.py`
You write `stratified_kfold` and `stratified_holdout` - every part keeps the share of low,
medium and high.

### `ml/fold_distances.py`
The trick that makes tuning fast: all the distances of one fold are kept in a matrix, so a new
k needs no new distances and a new weight changes one term. `FoldDistances` keeps the parts,
the weights, p, `kmax`, the class shares and the matrix; `column` is one feature's term;
`commit` keeps a change; `score` is the macro-F1 and the recall of high wines; `mean_score`
averages over the folds. You write `changed`, `nearest` and `predict`.

### `ml/callbacks.py`
The Observer pattern: the loops call `on_end` of every `Callback` after each round or epoch
(`stop` says when to end).
`HistoryLogger` keeps every row (and can save it); `Checkpoint.better` says if a value beats the
best. You write `Checkpoint.on_end` and `EarlyStopping.on_end`.

### `ml/tuning.py`
`scaled_folds` builds the inner folds with a scaler fitted on the inner training part only;
`tune_knn` runs the grid (scaling x p x alpha, and k) and chooses. You write `sweep_k` (stops
after 3 k values without a better score) and `choose` (near the best F1, the best recall of
high wines).

### `ml/weights.py`
`inner_folds` builds the folds for the weight search. You write `learn_weights` (coordinate
search: try each weight x 0, 0.5, 1.5, 2 and keep what helps).

### `ml/netfit.py`
`train_net` is the training loop shared by softmax and the network: shuffled batches, SGD with
momentum, class weights, the loss and F1 on validation, a checkpoint on the validation loss and
early stopping, and the best epoch's weights put back. You write `softmax`, `class_weights`,
`weighted_ce`, `output_grad` and `sgd_step`.

### `ml/softmax.py`
`SoftmaxClassifier`: `start` (small random weights), `params`, `forward`, `loss`, `fit` (makes
its own validation part when none is given), `predict_proba`, `predict`. You write `backward`.

### `ml/mlp.py`
`NeuralNetClassifier` - 12 inputs, H ReLU neurons with dropout, 3 outputs; it inherits the
training from the softmax. `start` uses He initialisation (keeps the signal's size); `params`.
You write `forward` and `backward`.

### `ml/evaluation.py`
`MODELS` (the 7 compared). `best_net` chooses the network's size, learning rate and dropout on a
validation part of the training fold. `nested_cv` runs the outer folds and collects every
model's results; `mean_std`; `optimistic` - the NOT nested score (settings chosen on the
reported folds), to show how much it lies. You write `run_fold`.

### `ml/prune.py`
You write `compare` (the k-d tree against the linear search: the same neighbours? how many
distances? how long?) and `curve` (how much of the data the tree must look at with 2..12
features).

### `ml/report.py`
`fig_k_curve`, `fig_lines`, `model_table`, `sum_confusion` and `write_report` - the evaluation
chapter in markdown and its figures.

### `ml/bundle.py`
A bundle is four JSON files (never pickle - unpickling a file can run any code in it):
`train.json` (the scaled training wines - k-NN keeps its data), `scaler.json`, `model.json`
(the features in order, the weights, k, p, alpha, the version) and `meta.json` (the date, the
results and the sha256 of each other file). `FILES`, `sha`, `save_bundle`; `Bundle` holds the
loaded parts. You write `Bundle.load` (the checks).

### `ml/grading.py`
The Facade pattern: `GradingService` builds the k-NN from a bundle; `explain` checks and scales
the wine and finds its neighbours; `info` is the model screen's data. You write `check_wine`,
`grade` and `audit` (a new wine is suspicious when most of its 5 nearest wines have another
grade).

---

## `data_access/` - the only place with SQL

### `data_access/schema.sql`
Training database: `wines` (every lab value with its `CHECK` range, quality, grade, source uci
or manual, approved, flagged, `dup_of`), `folds`, `evaluations` (every model on every fold),
`learned_weights`, `confusion`, `predictions`. Server database: `api_keys` (name, sha256,
role), `gradings` (every graded wine and its answer), `pending_wines` (wines from the lab waiting
for the admin). `ON DELETE CASCADE` and `CHECK` keep the data right inside the database.

### `data_access/db.py`
The Singleton pattern: `Database.get` gives one connection per file. `check_same_thread=False`
(the server's threads share it) and a lock, rows that act like dicts, `foreign_keys = ON`, WAL
and synchronous NORMAL. `write` and `read`. You write `write_many` (many rows, one transaction).

### `data_access/wine_repository.py`
`FEATURE_COLUMNS`, `GRADES`, `grade_name` and the `INSERT`. `WineRepository`: `add_manual` (a
fetched lab wine, not approved yet), `approve`, `waiting`, `count`, `by_grade`. You write
`add_many`, `training_set` and `duplicates`.

### `data_access/eval_repository.py`
`EvaluationRepository` - the experiments: `save_folds`, `add_weights`, `add_predictions`,
`runs`, `weight_stability` (how the learned weights moved between folds), `by_type` (red against
white), `table`. You write `add`.

### `data_access/server_repository.py`
`ServerRepository`: `add_key` and `find_key` (by the sha256), `add_grading`, `history` (my last
50), `add_pending`. You write `take_pending` (hand the waiting wines over once, then delete them).

---

## `server/` - machine B

### `server/keys.py`
`new_key` (24 random bytes as text) and `key_hash` (its sha256).

### `server/controller.py`
`COMMANDS` says which role each command needs; `error` is the shape of every error answer.
`ServerController` loads the server's bundle at the start (none yet is fine). Given: `grade`
(grades and saves it for history), `history`, `add_wine` (checks the wine and the quality 0..10,
audits it and puts it in the waiting list), `model_info`, `pending`. You write `handle` and
`deploy`.

### `server/grade_server.py`
`GradeServer` loads the certificate into a TLS context; `slots` allows 20 clients. `send`
writes one JSON line. `client_thread` runs for each connection: 30 s timeout, the TLS handshake,
"busy" when all slots are taken, and it always closes. `start`, `serve_forever` (one thread per
client, with the peer's address for deploy), `close`. You write `serve_client`.

---

## `controllers/` - between the windows and the server

### `controllers/grade_client.py`
`GradeClient` checks the server's certificate with `cert.pem`; `connect` opens TLS; `grade`,
`history`, `add_wine`, `model_info`, `pending` and `deploy` (sends the bundle's JSON files) are
one line each; `close`. You write `send` (the key, one new connection when the server closed a
quiet one, an error answer -> `WineGraderError`).

### `controllers/app_controller.py`
`EXAMPLE_RED` - the first red wine of the UCI file. `AppController`: `connect` (a wrong key fails
right here), `grade`, `add_wine` (the quality must be a whole number), `history`,
`refresh_model`, `close`. You write `parse` (12 boxes -> 12 numbers; "9,4" is read as 9.4; the
message names the bad box).

---

## `views/` - the lab window

### `views/style.py`
The look of the window. The colours are the lines at the top (`MAIN` burgundy, `BAD` red for
low, amber for medium, `GOOD` green for high, `CHART`) - change them to make the project yours.
`fonts` makes named fonts (`Title`, `Big`, `Bold`, `Large`) kept in `root.fonts` (otherwise
Python deletes them and Tk forgets them). `theme` sets the ttk "clam" theme in these colours,
with `Accent.TButton` for the main button of each screen and tables with coloured headings.
`plain_tk` gives plain tk widgets the same colours. `charts` sets matplotlib's colours and grid.
`apply` does it all and draws the title bar; `status_bar` adds the bottom line.

### `views/widgets.py`
`LABELS` - the 12 boxes with their units. `WineForm` is the 12-box form (`texts` reads it,
`fill` fills it). `Table` is a `Treeview` with a scroll bar (`show` replaces the rows).

### `views/app.py`
`WineApp`: first the login (server and access key; Enter connects). `connect` builds the four
tabs and shows the model; `status` writes the bottom bar; History loads when you open it;
`quit_app` closes the connection, then the window.

### `views/classify_view.py`
`ClassifyView`: the form (filled with the example), Grade this wine, Example: a red wine; the
grade in its colour and how sure, "N of the 5 most similar wines are ...", and a table of this
wine next to its 5 neighbours, feature by feature. `COLOURS`. `grade` asks the controller; a bad
box clears the answer and says which box. You write `show`.

### `views/model_view.py`
`ModelView`: the version, the date, how many wines, the settings, the nested CV results, and a
bar chart of the learned weight of every feature (1 = like the others, 0 = ignored). `refresh`
asks the server again; `show` draws it.

### `views/history_view.py`
`HistoryView`: Refresh and my last gradings (when, grade, how sure, alcohol, volatile acidity,
red, model). `refresh` fills it.

### `views/add_wine_view.py`
`AddWineView`: the form, the tasting score, Send for approval. `send` sends it and says if the
most similar wines disagree.

---

## `data/`

`winequality-red.csv` (1,599 wines) and `winequality-white.csv` (4,898) - Wine Quality from UCI
(Cortez et al., 2009, CC BY 4.0): 11 lab values and the tasting score, split by `;`.

## `tests/`

80 tests, `python -m pytest -q`. `conftest.py`: `make_wines` / `wines` (300 fake wines whose
grade depends on alcohol and volatile acidity - the rest is noise), `cfg` (the settings with
every file in a temporary folder), `real_wine` (the example red wine, with any value changed),
`bundle_dir` (a small bundle of 200 made-up wines). Each test file checks one part;
[`04_build/`](../04_build/README.md) says which stage turns which test green.
