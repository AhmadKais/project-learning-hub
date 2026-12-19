# Every file of WineGrader

Made by `tools/make_files_map.py` from the code itself - so it is always up to date.
**given** = it is complete in `starter/`, read it and understand it (you will be asked about it).
**you - stage N** = it is empty in `starter/`; the step-by-step help is in [`06_solve/`](../06_solve/README.md).
The ready-made parts are explained in words in [`given_code.md`](given_code.md).

## The folders

| Folder | Files | What is in it |
|---|---|---|
| `./` | 11 | the programs you run, the settings, the one-time tools |
| `controllers/` | 3 | between the windows and the rest: the windows call only these |
| `data_access/` | 5 | the database: one class per table, SQL only here |
| `ml/` | 25 | the machine learning: data, features, models, training, measuring |
| `server/` | 4 | the TLS server: sockets, threads, the commands, logins and keys |
| `tests/` | 17 | the automatic tests (pytest) |
| `views/` | 8 | the windows (Tkinter): they show things and call a controller, nothing more |

## `./`

### `add_key.py` (16 lines) - given

Machine B: make an access key. python add_key.py NAME [lab|admin] The key is printed ONCE - only its sha256 is stored.

### `analyse.py` (35 lines) - given

Machine A: the data chapter of the book - reports/analysis.md and reports/figures/.

### `approve_wines.py` (40 lines) - given

Machine A: wines added in the lab enter the training data only after you approve them. python approve_wines.py fetch [server-ip] take the waiting wines (asks for the admin key) python approve_wines.py list show what waits here python approve_wines.py approve ID [ID ...] approve; train.py uses them next time

### `config.py` (62 lines) - given

All the settings of WineGrader in one place.

### `deploy.py` (17 lines) - given

Machine A: send bundles/current to the server. python deploy.py [server-ip] (asks for the admin key)

### `evaluate.py` (77 lines) - given

Machine A: the whole honest measurement - nested CV, baselines, the k-d tree, red / white. python evaluate.py (about 3 minutes)

### `import_data.py` (25 lines) - given

Machine A, once: read the two UCI files into the training database. python import_data.py

### `make_cert.py` (20 lines) - given

Make the server's self-signed certificate once: python make_cert.py [server-ip]

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `make_cert` | function | given | [explained here](given_code.md#make_certpy) |

### `run_client.py` (6 lines) - given

The lab application. python run_client.py

### `run_server.py` (22 lines) - given

Machine B: the grading server. python run_server.py [server-ip]

### `train.py` (40 lines) - given

Machine A: the final model on all the wines, then the bundle in bundles/current. python train.py (about a minute)

## `controllers/`

### `controllers/__init__.py` (0 lines) - given

-

### `controllers/app_controller.py` (54 lines) - **you write parts of it**

Between the lab windows and the server. The windows never open sockets themselves.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `AppController` | class | given | [explained here](given_code.md#controllersapp_controllerpy) |
| `AppController.__init__` | constructor | given | [explained here](given_code.md#controllersapp_controllerpy) |
| `AppController.connect` | function | given | [explained here](given_code.md#controllersapp_controllerpy) |
| `AppController.parse` | function | **you - stage 7b** | The 12 text boxes -> 12 numbers, with a message naming the bad box. |
| `AppController.grade` | function | given | [explained here](given_code.md#controllersapp_controllerpy) |
| `AppController.add_wine` | function | given | [explained here](given_code.md#controllersapp_controllerpy) |
| `AppController.history` | function | given | [explained here](given_code.md#controllersapp_controllerpy) |
| `AppController.refresh_model` | function | given | [explained here](given_code.md#controllersapp_controllerpy) |
| `AppController.close` | function | given | [explained here](given_code.md#controllersapp_controllerpy) |

### `controllers/grade_client.py` (63 lines) - **you write parts of it**

The client side of the protocol: a TLS socket, one JSON line out, one line back.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `GradeClient` | class | given | [explained here](given_code.md#controllersgrade_clientpy) |
| `GradeClient.__init__` | constructor | given | [explained here](given_code.md#controllersgrade_clientpy) |
| `GradeClient.connect` | function | given | [explained here](given_code.md#controllersgrade_clientpy) |
| `GradeClient.send` | function | **you - stage 7b** | Connect if needed (TLS, check the certificate), send {"cmd", "key", ...} as one line, read one line. The server closes a quiet connection: no line or an OSError -> close and try ONE more time; still nothing -> WineGraderError("cannot reach the server: ..."). status not ok -> WineGraderError(message). |
| `GradeClient.grade` | function | given | [explained here](given_code.md#controllersgrade_clientpy) |
| `GradeClient.history` | function | given | [explained here](given_code.md#controllersgrade_clientpy) |
| `GradeClient.add_wine` | function | given | [explained here](given_code.md#controllersgrade_clientpy) |
| `GradeClient.model_info` | function | given | [explained here](given_code.md#controllersgrade_clientpy) |
| `GradeClient.pending` | function | given | [explained here](given_code.md#controllersgrade_clientpy) |
| `GradeClient.deploy` | function | given | [explained here](given_code.md#controllersgrade_clientpy) |
| `GradeClient.close` | function | given | [explained here](given_code.md#controllersgrade_clientpy) |

## `data_access/`

### `data_access/__init__.py` (0 lines) - given

-

### `data_access/db.py` (41 lines) - **you write parts of it**

One connection for the whole program, with the settings we always want.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `Database` | class | given | [explained here](given_code.md#data_accessdbpy) |
| `Database.get` | function | given | Singleton per file: every part of the program shares one connection. |
| `Database.__init__` | constructor | given | [explained here](given_code.md#data_accessdbpy) |
| `Database.write` | function | given | [explained here](given_code.md#data_accessdbpy) |
| `Database.write_many` | function | **you - stage 1** | Many rows in ONE transaction: one commit instead of thousands. |
| `Database.read` | function | given | [explained here](given_code.md#data_accessdbpy) |

### `data_access/eval_repository.py` (58 lines) - **you write parts of it**

The SQL of the experiments: folds, evaluations, weights, confusion matrices, predictions.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `EvaluationRepository` | class | given | [explained here](given_code.md#data_accesseval_repositorypy) |
| `EvaluationRepository.__init__` | constructor | given | [explained here](given_code.md#data_accesseval_repositorypy) |
| `EvaluationRepository.save_folds` | function | given | [explained here](given_code.md#data_accesseval_repositorypy) |
| `EvaluationRepository.add` | function | **you - stage 7a** | Insert one evaluation row (settings may be missing -> NULL), then the non-zero cells of its confusion matrix. Return its id. |
| `EvaluationRepository.add_weights` | function | given | [explained here](given_code.md#data_accesseval_repositorypy) |
| `EvaluationRepository.add_predictions` | function | given | [explained here](given_code.md#data_accesseval_repositorypy) |
| `EvaluationRepository.runs` | function | given | [explained here](given_code.md#data_accesseval_repositorypy) |
| `EvaluationRepository.weight_stability` | function | given | [explained here](given_code.md#data_accesseval_repositorypy) |
| `EvaluationRepository.by_type` | function | given | [explained here](given_code.md#data_accesseval_repositorypy) |
| `EvaluationRepository.table` | function | given | [explained here](given_code.md#data_accesseval_repositorypy) |

### `data_access/server_repository.py` (41 lines) - **you write parts of it**

The server's SQL: access keys, the history of gradings, wines waiting for approval.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `ServerRepository` | class | given | [explained here](given_code.md#data_accessserver_repositorypy) |
| `ServerRepository.__init__` | constructor | given | [explained here](given_code.md#data_accessserver_repositorypy) |
| `ServerRepository.add_key` | function | given | [explained here](given_code.md#data_accessserver_repositorypy) |
| `ServerRepository.find_key` | function | given | [explained here](given_code.md#data_accessserver_repositorypy) |
| `ServerRepository.add_grading` | function | given | [explained here](given_code.md#data_accessserver_repositorypy) |
| `ServerRepository.history` | function | given | [explained here](given_code.md#data_accessserver_repositorypy) |
| `ServerRepository.add_pending` | function | given | [explained here](given_code.md#data_accessserver_repositorypy) |
| `ServerRepository.take_pending` | function | **you - stage 7a** | Hand the waiting wines to the training station, once. |

### `data_access/wine_repository.py` (56 lines) - **you write parts of it**

All the SQL about wines.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `grade_name` | function | given | [explained here](given_code.md#data_accesswine_repositorypy) |
| `WineRepository` | class | given | [explained here](given_code.md#data_accesswine_repositorypy) |
| `WineRepository.__init__` | constructor | given | [explained here](given_code.md#data_accesswine_repositorypy) |
| `WineRepository.add_many` | function | **you - stage 1** | Insert every wine (12 values, quality, grade name, source, approved 1, flagged 0) with write_many and get their ids. Then set dup_of: for every row i with dup_of[i] >= 0, UPDATE dup_of = ids[dup_of[i]] for ids[i]. Return the ids. |
| `WineRepository.add_manual` | function | given | [explained here](given_code.md#data_accesswine_repositorypy) |
| `WineRepository.approve` | function | given | [explained here](given_code.md#data_accesswine_repositorypy) |
| `WineRepository.waiting` | function | given | [explained here](given_code.md#data_accesswine_repositorypy) |
| `WineRepository.training_set` | function | **you - stage 1** | Every wine that may be learned from: not a copy, and approved. |
| `WineRepository.count` | function | given | [explained here](given_code.md#data_accesswine_repositorypy) |
| `WineRepository.duplicates` | function | **you - stage 2** | One SQL query: how many wines have dup_of, and their percent of all the wines (rounded to 1 place). Return {"duplicates": n, "pct": p}. |
| `WineRepository.by_grade` | function | given | [explained here](given_code.md#data_accesswine_repositorypy) |

## `ml/`

### `ml/__init__.py` (0 lines) - given

-

### `ml/analysis.py` (41 lines) - **you write parts of it**

The data chapter: class shares, histograms, correlations, red against white.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `correlations` | function | **you - stage 2** | For every column of X: the correlation with quality (np.corrcoef). Return an array. |
| `fig_histograms` | function | given | [explained here](given_code.md#mlanalysispy) |
| `fig_correlation` | function | given | [explained here](given_code.md#mlanalysispy) |
| `fig_bars` | function | given | [explained here](given_code.md#mlanalysispy) |

### `ml/baselines.py` (27 lines) - **you write parts of it**

Two models to beat: always the most common grade, and the nearest class centre.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `MajorityClassifier` | class | given | [explained here](given_code.md#mlbaselinespy) |
| `MajorityClassifier.fit` | function | given | [explained here](given_code.md#mlbaselinespy) |
| `MajorityClassifier.predict` | function | given | [explained here](given_code.md#mlbaselinespy) |
| `CentroidClassifier` | class | given | [explained here](given_code.md#mlbaselinespy) |
| `CentroidClassifier.fit` | function | **you - stage 4** | The mean wine of every grade. |
| `CentroidClassifier.predict` | function | **you - stage 4** | For every wine: the grade whose mean is nearest (squared Euclidean). |

### `ml/bundle.py` (67 lines) - **you write parts of it**

The model bundle: four JSON files (never pickle) and the sha256 of each. The contract between the two machines: the feature names in their order.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `sha` | function | given | [explained here](given_code.md#mlbundlepy) |
| `save_bundle` | function | given | [explained here](given_code.md#mlbundlepy) |
| `Bundle` | class | given | [explained here](given_code.md#mlbundlepy) |
| `Bundle.__init__` | constructor | given | [explained here](given_code.md#mlbundlepy) |
| `Bundle.load` | function | **you - stage 7a** | All 4 files are there; the sha256 of every file equals meta; the feature names equal ours, in order; sizes, p, k, labels and weights make sense. Any problem -> BundleError. |

### `ml/callbacks.py` (58 lines) - **you write parts of it**

Small observers called at the end of every round / epoch. They log, keep the best, and say when to stop.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `Callback` | class | given | [explained here](given_code.md#mlcallbackspy) |
| `Callback.on_end` | function | given | [explained here](given_code.md#mlcallbackspy) |
| `HistoryLogger` | class | given | [explained here](given_code.md#mlcallbackspy) |
| `HistoryLogger.__init__` | constructor | given | [explained here](given_code.md#mlcallbackspy) |
| `HistoryLogger.on_end` | function | given | [explained here](given_code.md#mlcallbackspy) |
| `Checkpoint` | class | given | [explained here](given_code.md#mlcallbackspy) |
| `Checkpoint.__init__` | constructor | given | [explained here](given_code.md#mlcallbackspy) |
| `Checkpoint.better` | function | given | [explained here](given_code.md#mlcallbackspy) |
| `Checkpoint.on_end` | function | **you - stage 6** | A better value of `watch` (bigger for max, smaller for min) -> keep it, a deep copy of logs["state"] and the step. |
| `EarlyStopping` | class | given | [explained here](given_code.md#mlcallbackspy) |
| `EarlyStopping.__init__` | constructor | given | [explained here](given_code.md#mlcallbackspy) |
| `EarlyStopping.on_end` | function | **you - stage 6** | Better by more than min_delta -> remember it, wait = 0. Otherwise wait + 1; stop = True when wait reaches patience. |

### `ml/classifier.py` (22 lines) - given

The contract every model follows, and the answer for one wine.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `Prediction` | class | given | [explained here](given_code.md#mlclassifierpy) |
| `Classifier` | class | given | [explained here](given_code.md#mlclassifierpy) |
| `Classifier.fit` | function | given | [explained here](given_code.md#mlclassifierpy) |
| `Classifier.predict` | function | given | [explained here](given_code.md#mlclassifierpy) |

### `ml/errors.py` (6 lines) - given

-

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `WineGraderError` | class | given | A problem the user should read: the message is for people. |
| `BundleError` | class | given | [explained here](given_code.md#mlerrorspy) |

### `ml/evaluation.py` (83 lines) - **you write parts of it**

Nested cross-validation: the outer test fold is never seen by scaling, tuning or weight learning.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `best_net` | function | given | The network grid, chosen on a validation part of the training fold. |
| `run_fold` | function | **you - stage 6b** | On the training rows only: tune k-NN, fit the chosen scaler, learn the weights, a z-score scaler for the others. Fit the 6 models, predict the test rows, time it; the best network from best_net. Return (out, extra). |
| `nested_cv` | function | given | [explained here](given_code.md#mlevaluationpy) |
| `mean_std` | function | given | [explained here](given_code.md#mlevaluationpy) |
| `optimistic` | function | given | Not nested: the settings are chosen on the same folds that report the score - too good. |

### `ml/fold_distances.py` (56 lines) - **you write parts of it**

All the distances of one validation fold, kept in a matrix. Changing one weight changes only one term of every distance: D_new = D + (w_new - w_old) * |a_i - b_i| ** p.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `FoldDistances` | class | given | [explained here](given_code.md#mlfold_distancespy) |
| `FoldDistances.__init__` | constructor | given | [explained here](given_code.md#mlfold_distancespy) |
| `FoldDistances.column` | function | given | [explained here](given_code.md#mlfold_distancespy) |
| `FoldDistances.changed` | function | **you - stage 6** | A new matrix where feature i has weight new_w: D + (new_w - w[i]) * column(i). Do not change self. |
| `FoldDistances.commit` | function | given | [explained here](given_code.md#mlfold_distancespy) |
| `FoldDistances.nearest` | function | **you - stage 6** | The kmax nearest training wines of every validation wine, nearest first. |
| `FoldDistances.predict` | function | **you - stage 6** | The same vote as k-NN, for all the validation wines at once: the first k neighbours, root the distances, votes, a score per grade, the tie rule (the nearest wins a tie). |
| `FoldDistances.score` | function | given | [explained here](given_code.md#mlfold_distancespy) |
| `mean_score` | function | given | [explained here](given_code.md#mlfold_distancespy) |

### `ml/folds.py` (21 lines) - **you write parts of it**

Stratified folds: every fold keeps the share of low / medium / high of the whole data.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `stratified_kfold` | function | **you - stage 4** | For every grade: shuffle its rows with the seed and deal them to the folds one by one (0, 1, 2, 3, 4, 0, ...). Return [(train rows, test rows)] for every fold. |
| `stratified_holdout` | function | **you - stage 4** | For every grade: shuffle with the seed; the first round(n * part) rows go to validation. Return (train rows, validation rows), both sorted. |

### `ml/grading.py` (59 lines) - **you write parts of it**

The facade the server calls: 12 raw lab values in, the grade with its explanation out.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `check_wine` | function | **you - stage 7a** | A list of 12 real numbers (not bool, not NaN), each inside its range, is_red 0 or 1 -> a numpy array. Otherwise WineGraderError naming the value. |
| `GradingService` | class | given | [explained here](given_code.md#mlgradingpy) |
| `GradingService.__init__` | constructor | given | [explained here](given_code.md#mlgradingpy) |
| `GradingService.explain` | function | given | [explained here](given_code.md#mlgradingpy) |
| `GradingService.grade` | function | **you - stage 7a** | Explain the wine; the 5 nearest as [wine id, grade name, distance, the 12 values back in lab units]; return grade, confidence, neighbours, model_version. |
| `GradingService.audit` | function | **you - stage 7a** | A new wine is suspicious when most of its 5 nearest wines have another grade. |
| `GradingService.info` | function | given | [explained here](given_code.md#mlgradingpy) |

### `ml/index.py` (44 lines) - **you write parts of it**

Neighbour search. Every index answers query(v, k) with (powered distance, row) pairs, nearest first; equal distances are ordered by row, so two indexes can be compared exactly.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `NeighbourIndex` | class | given | [explained here](given_code.md#mlindexpy) |
| `NeighbourIndex.build` | function | given | [explained here](given_code.md#mlindexpy) |
| `NeighbourIndex.make` | function | given | [explained here](given_code.md#mlindexpy) |
| `NeighbourIndex.query` | function | given | [explained here](given_code.md#mlindexpy) |
| `NeighbourIndex.mean_calcs` | function | given | [explained here](given_code.md#mlindexpy) |
| `LinearIndex` | class | given | [explained here](given_code.md#mlindexpy) |
| `LinearIndex.query` | function | **you - stage 3** | powered distance to every wine; count them in calcs and the query in queries; the k smallest with a STABLE sort (equal distances: the smaller row first). Return [(distance, row)]. |
| `make_index` | function | given | [explained here](given_code.md#mlindexpy) |

### `ml/kdtree.py` (57 lines) - **you write parts of it**

A k-d tree: split by the widest feature at the median position; prune a side that cannot be closer.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `KDTreeIndex` | class | given | [explained here](given_code.md#mlkdtreepy) |
| `KDTreeIndex.__init__` | constructor | given | [explained here](given_code.md#mlkdtreepy) |
| `KDTreeIndex.make` | function | given | [explained here](given_code.md#mlkdtreepy) |
| `KDTreeIndex.split` | function | **you - stage 5** | Few rows (<= leaf) -> ("leaf", rows). Otherwise the axis with the widest spread (max - min, times its weight); all the same -> a leaf. Sort the rows by that axis (stable), cut at the middle POSITION; median = the value at the middle. Return ("node", axis, median, left, right). |
| `KDTreeIndex.query` | function | given | [explained here](given_code.md#mlkdtreepy) |
| `KDTreeIndex.push` | function | **you - stage 5** | The heap keeps the k best as (-distance, -row). Not full -> push. Full -> replace the worst (heap[0]) if the new item is bigger (closer, or as close with a smaller row). |
| `KDTreeIndex.search` | function | **you - stage 5** | A leaf: the powered distance to its rows, count them, push each. A node: search the near side first, then the far side ONLY if the heap is not full or w[axis] * |v[axis] - median| ** p <= the worst distance so far. |

### `ml/knn.py` (41 lines) - **you write parts of it**

k nearest neighbours: closer wines vote louder, rare grades are lifted by alpha.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `vote` | function | **you - stage 4** | Every neighbour adds 1 / (d + 1e-9) / prior[label] ** alpha to its grade. The best score wins; a tie goes to the grade of the nearest neighbour if it is in the tie. Return (grade, best score / all scores). |
| `KNNClassifier` | class | given | [explained here](given_code.md#mlknnpy) |
| `KNNClassifier.__init__` | constructor | given | [explained here](given_code.md#mlknnpy) |
| `KNNClassifier.fit` | function | **you - stage 4** | Keep y; prior = the share of every grade; weights = ones if None; build the index (make_index) on X with the weights and p. |
| `KNNClassifier.explain` | function | **you - stage 4** | query the k nearest; distance = powered ** (1 / p); labels; vote. Return Prediction(grade, confidence, ((row, label, distance), ...)). |
| `KNNClassifier.predict` | function | given | [explained here](given_code.md#mlknnpy) |

### `ml/loader.py` (81 lines) - **you write parts of it**

Read the two UCI files, check every row, join red and white, find exact duplicates.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `DataError` | class | given | [explained here](given_code.md#mlloaderpy) |
| `to_grade` | function | **you - stage 1** | Quality 3-5 -> 0 (low), 6 -> 1 (medium), 7-9 -> 2 (high). |
| `check_row` | function | **you - stage 1** | Go over the 12 values with their names; the first value outside its range in cfg.RANGES -> return a message "name = value is outside low..high". All good -> None. |
| `read_csv` | function | **you - stage 1** | Refuse a file bigger than cfg.MAX_FILE and a header that is not the 12 UCI columns (DataError). For every other line: 12 columns, all numbers, the 11 values + is_red pass check_row, quality 0..10. A good line -> (12 values, quality); a bad one -> a message "line N: why". Return (rows, errors). |
| `load_both` | function | given | [explained here](given_code.md#mlloaderpy) |
| `find_duplicates` | function | **you - stage 1** | dup_of[i] = the index of the first identical row, or -1 for the first copy. |
| `outliers` | function | **you - stage 2** | z = |X - column mean| / column std (+1e-12). Every cell with z > cfg.OUTLIER_STD -> (row, feature name, value). They are reported, never deleted. |

### `ml/metrics.py` (20 lines) - **you write parts of it**

Weighted Minkowski distance. For ranking we keep the p-th power (no root): same order, less work.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `weighted_minkowski` | function | **you - stage 3** | (sum of w * |a - b| ** p) ** (1 / p). |
| `powered` | function | **you - stage 3** | The p-th power of the distance from one wine a to every row of B. |
| `powered_matrix` | function | **you - stage 3** | D[i, j] = the p-th power of the distance from A[i] to B[j], one feature at a time. |

### `ml/mlp.py` (43 lines) - **you write parts of it**

A small network: 12 inputs -> H ReLU neurons (with dropout) -> 3 softmax outputs.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `NeuralNetClassifier` | class | given | [explained here](given_code.md#mlmlppy) |
| `NeuralNetClassifier.__init__` | constructor | given | [explained here](given_code.md#mlmlppy) |
| `NeuralNetClassifier.start` | function | given | [explained here](given_code.md#mlmlppy) |
| `NeuralNetClassifier.params` | function | given | [explained here](given_code.md#mlmlppy) |
| `NeuralNetClassifier.forward` | function | **you - stage 6b** | A1 = X W1 + b1; H = ReLU(A1); in training with dropout: a random mask (keep with 1 - dropout, divided by 1 - dropout); softmax(H W2 + b2). |
| `NeuralNetClassifier.backward` | function | **you - stage 6b** | d2 = output_grad; dW2 = H.T d2; db2; dH = d2 W2.T (times the mask); dA1 = dH * (A1 > 0); dW1 = X.T dA1; db1. Return [dW1, db1, dW2, db2]. |

### `ml/netfit.py` (59 lines) - **you write parts of it**

The training loop shared by softmax and the network: batches, SGD with momentum, callbacks.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `softmax` | function | **you - stage 6b** | Subtract the biggest score of each row, exp, divide by the row sum. |
| `class_weights` | function | **you - stage 6b** | n / (3 * count of each grade): a mistake on a rare grade costs more. |
| `weighted_ce` | function | **you - stage 6b** | The mean of cw[y] * -log(the probability of the right grade + 1e-12). |
| `output_grad` | function | **you - stage 6b** | d loss / d scores for softmax + weighted cross-entropy: cw[y] * (P - Y) / n. |
| `sgd_step` | function | **you - stage 6b** | For each parameter: v = momentum * v - lr * g; p += v (in place). |
| `train_net` | function | given | [explained here](given_code.md#mlnetfitpy) |

### `ml/prune.py` (36 lines) - **you write parts of it**

Does the k-d tree pay? Count distance calculations and time, with fewer or more features.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `compare` | function | **you - stage 8** | Build both indexes; query every wine with both, time each; count the queries with the same answer. Return same, queries, the mean distance count of each and the median ms of each. |
| `curve` | function | **you - stage 8** | Keep only the m strongest features and see how much of the data the tree must look at. |

### `ml/report.py` (84 lines) - given

Write reports/evaluation.md and its figures. Figures are made without pyplot, so no window opens.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `fig_k_curve` | function | given | [explained here](given_code.md#mlreportpy) |
| `fig_lines` | function | given | [explained here](given_code.md#mlreportpy) |
| `model_table` | function | given | [explained here](given_code.md#mlreportpy) |
| `write_report` | function | given | [explained here](given_code.md#mlreportpy) |
| `sum_confusion` | function | given | [explained here](given_code.md#mlreportpy) |

### `ml/scaler.py` (50 lines) - **you write parts of it**

Scalers: learn from the training part only, then change train and test the same way.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `StandardScaler` | class | given | [explained here](given_code.md#mlscalerpy) |
| `StandardScaler.fit` | function | **you - stage 3** | a = the mean of every column, b = the std of every column; a std of 0 becomes 1. Return self. |
| `StandardScaler.transform` | function | **you - stage 3** | (X - a) / b. |
| `StandardScaler.inverse` | function | **you - stage 3** | X * b + a - back to lab units, to show the neighbours. |
| `StandardScaler.to_dict` | function | given | [explained here](given_code.md#mlscalerpy) |
| `MinMaxScaler` | class | given | [explained here](given_code.md#mlscalerpy) |
| `MinMaxScaler.fit` | function | **you - stage 3** | a = the column minimum, b = max - min (0 becomes 1). transform is the same as the parent's. |
| `NoScaler` | class | given | [explained here](given_code.md#mlscalerpy) |
| `NoScaler.fit` | function | given | [explained here](given_code.md#mlscalerpy) |
| `make_scaler` | function | given | [explained here](given_code.md#mlscalerpy) |
| `from_dict` | function | given | [explained here](given_code.md#mlscalerpy) |

### `ml/scores.py` (32 lines) - **you write parts of it**

Accuracy, the confusion matrix, precision / recall / F1 per class and macro-F1.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `confusion` | function | **you - stage 4** | A 3 x 3 matrix: row = the true grade, column = the predicted one (np.add.at). |
| `per_class` | function | **you - stage 4** | From the matrix: precision = diagonal / column sums, recall = diagonal / row sums, F1 = 2PR / (P + R); 0 where a sum is 0. |
| `macro_f1` | function | given | [explained here](given_code.md#mlscorespy) |
| `accuracy` | function | given | [explained here](given_code.md#mlscorespy) |
| `summary` | function | given | [explained here](given_code.md#mlscorespy) |

### `ml/softmax.py` (47 lines) - **you write parts of it**

Softmax regression: one layer, three scores, written from scratch.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `SoftmaxClassifier` | class | given | [explained here](given_code.md#mlsoftmaxpy) |
| `SoftmaxClassifier.__init__` | constructor | given | [explained here](given_code.md#mlsoftmaxpy) |
| `SoftmaxClassifier.start` | function | given | [explained here](given_code.md#mlsoftmaxpy) |
| `SoftmaxClassifier.params` | function | given | [explained here](given_code.md#mlsoftmaxpy) |
| `SoftmaxClassifier.forward` | function | given | [explained here](given_code.md#mlsoftmaxpy) |
| `SoftmaxClassifier.loss` | function | given | [explained here](given_code.md#mlsoftmaxpy) |
| `SoftmaxClassifier.backward` | function | **you - stage 6b** | G = output_grad; dW = X.T @ G; db = the column sums of G. |
| `SoftmaxClassifier.fit` | function | given | [explained here](given_code.md#mlsoftmaxpy) |
| `SoftmaxClassifier.predict_proba` | function | given | [explained here](given_code.md#mlsoftmaxpy) |
| `SoftmaxClassifier.predict` | function | given | [explained here](given_code.md#mlsoftmaxpy) |

### `ml/tuning.py` (47 lines) - **you write parts of it**

The grid of the proposal, measured by inner cross-validation on the training part only.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `scaled_folds` | function | given | [explained here](given_code.md#mltuningpy) |
| `sweep_k` | function | **you - stage 6** | For every k in cfg.KS: the mean (macro-F1, recall of high) over the folds; a row per k; stop when EarlyStopping (patience cfg.K_PATIENCE) says so. |
| `choose` | function | **you - stage 6** | Among the settings within near_best of the best F1, take the best recall of high wines. |
| `tune_knn` | function | given | [explained here](given_code.md#mltuningpy) |

### `ml/weights.py` (39 lines) - **you write parts of it**

Learn one weight per feature by coordinate search: try w[i] * 0 / 0.5 / 1.5 / 2, keep what helps.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `inner_folds` | function | given | [explained here](given_code.md#mlweightspy) |
| `learn_weights` | function | **you - stage 6** | Start with all weights 1 and the score of the inner folds. In every round, for every feature and every factor: try w[i] * factor on all the folds (changed + nearest); better by more than MIN_GAIN -> commit it. Call the callbacks at the end of every round (round 0 too); stop when one says stop. Return (w, best score). |

## `server/`

### `server/__init__.py` (0 lines) - given

-

### `server/controller.py` (90 lines) - **you write parts of it**

Every command of the protocol: check the key, check the input, answer with one dict.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `error` | function | given | [explained here](given_code.md#servercontrollerpy) |
| `ServerController` | class | given | [explained here](given_code.md#servercontrollerpy) |
| `ServerController.__init__` | constructor | given | [explained here](given_code.md#servercontrollerpy) |
| `ServerController.handle` | function | **you - stage 7b** | A known cmd; a known key (by its hash); admin commands need the admin role; deploy only from cfg.DEPLOY_FROM; no model -> no_model. Call the command; WineGraderError -> bad_input. |
| `ServerController.grade` | function | given | [explained here](given_code.md#servercontrollerpy) |
| `ServerController.history` | function | given | [explained here](given_code.md#servercontrollerpy) |
| `ServerController.add_wine` | function | given | [explained here](given_code.md#servercontrollerpy) |
| `ServerController.model_info` | function | given | [explained here](given_code.md#servercontrollerpy) |
| `ServerController.pending` | function | given | [explained here](given_code.md#servercontrollerpy) |
| `ServerController.deploy` | function | **you - stage 7b** | Exactly the 4 files. Write them to a NEW folder, load and check them (GradingService). A problem -> delete the folder, the old model stays. Good -> swap the folder and the service under the lock. |

### `server/grade_server.py` (73 lines) - **you write parts of it**

The grading server on machine B: TCP + TLS, one thread per client, one JSON line per message.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `GradeServer` | class | given | [explained here](given_code.md#servergrade_serverpy) |
| `GradeServer.__init__` | constructor | given | [explained here](given_code.md#servergrade_serverpy) |
| `GradeServer.send` | function | given | [explained here](given_code.md#servergrade_serverpy) |
| `GradeServer.serve_client` | function | **you - stage 7b** | Read lines with a limit; too long -> too_large and stop. More than MAX_PER_SECOND in one second -> slow_down. Not JSON -> bad_request and stop. Otherwise send controller.handle(msg, peer). |
| `GradeServer.client_thread` | function | given | [explained here](given_code.md#servergrade_serverpy) |
| `GradeServer.start` | function | given | [explained here](given_code.md#servergrade_serverpy) |
| `GradeServer.serve_forever` | function | given | [explained here](given_code.md#servergrade_serverpy) |
| `GradeServer.close` | function | given | [explained here](given_code.md#servergrade_serverpy) |

### `server/keys.py` (11 lines) - given

Access keys: long random strings. Only their sha256 is stored, like a password that nobody chose.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `new_key` | function | given | [explained here](given_code.md#serverkeyspy) |
| `key_hash` | function | given | [explained here](given_code.md#serverkeyspy) |

## `views/`

### `views/__init__.py` (0 lines) - given

-

### `views/add_wine_view.py` (32 lines) - given

Send a new wine with its tasting score. It waits for the admin before anything learns from it.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `AddWineView` | class | given | [explained here](given_code.md#viewsadd_wine_viewpy) |
| `AddWineView.__init__` | constructor | given | [explained here](given_code.md#viewsadd_wine_viewpy) |
| `AddWineView.send` | function | given | [explained here](given_code.md#viewsadd_wine_viewpy) |

### `views/app.py` (62 lines) - given

The lab application: log in with your access key, then four tabs.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `WineApp` | class | given | [explained here](given_code.md#viewsapppy) |
| `WineApp.__init__` | constructor | given | [explained here](given_code.md#viewsapppy) |
| `WineApp.status` | function | given | [explained here](given_code.md#viewsapppy) |
| `WineApp.connect` | function | given | [explained here](given_code.md#viewsapppy) |
| `WineApp.quit_app` | function | given | [explained here](given_code.md#viewsapppy) |

### `views/classify_view.py` (58 lines) - **you write parts of it**

Grade one wine and show why: the five most similar wines, feature by feature.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `ClassifyView` | class | given | [explained here](given_code.md#viewsclassify_viewpy) |
| `ClassifyView.__init__` | constructor | given | [explained here](given_code.md#viewsclassify_viewpy) |
| `ClassifyView.grade` | function | given | [explained here](given_code.md#viewsclassify_viewpy) |
| `ClassifyView.show` | function | **you - stage 7b** | The grade in its colour with the confidence, "N of the 5 most similar wines are ...", and the table: wine #, grade, distance, then every feature for this wine and the 5 neighbours. |

### `views/history_view.py` (25 lines) - given

My last gradings, as the server remembers them.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `HistoryView` | class | given | [explained here](given_code.md#viewshistory_viewpy) |
| `HistoryView.__init__` | constructor | given | [explained here](given_code.md#viewshistory_viewpy) |
| `HistoryView.refresh` | function | given | [explained here](given_code.md#viewshistory_viewpy) |

### `views/model_view.py` (46 lines) - given

What model the server runs: its settings, its results, and the weight of every feature.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `ModelView` | class | given | [explained here](given_code.md#viewsmodel_viewpy) |
| `ModelView.__init__` | constructor | given | [explained here](given_code.md#viewsmodel_viewpy) |
| `ModelView.refresh` | function | given | [explained here](given_code.md#viewsmodel_viewpy) |
| `ModelView.show` | function | given | [explained here](given_code.md#viewsmodel_viewpy) |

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

### `views/widgets.py` (44 lines) - given

Pieces the screens share: the 12-box wine form and a simple table.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `WineForm` | class | given | [explained here](given_code.md#viewswidgetspy) |
| `WineForm.__init__` | constructor | given | [explained here](given_code.md#viewswidgetspy) |
| `WineForm.texts` | function | given | [explained here](given_code.md#viewswidgetspy) |
| `WineForm.fill` | function | given | [explained here](given_code.md#viewswidgetspy) |
| `Table` | class | given | [explained here](given_code.md#viewswidgetspy) |
| `Table.__init__` | constructor | given | [explained here](given_code.md#viewswidgetspy) |
| `Table.show` | function | given | [explained here](given_code.md#viewswidgetspy) |

## The tests

| File | Tests | What it checks |
|---|---|---|
| `tests/__init__.py` | 0 | - |
| `tests/conftest.py` | 0 | - |
| `tests/test_analysis.py` | 3 | - |
| `tests/test_bundle_grading.py` | 8 | - |
| `tests/test_callbacks_weights.py` | 6 | - |
| `tests/test_controllers_layers.py` | 4 | - |
| `tests/test_evaluation.py` | 2 | - |
| `tests/test_folds_distances.py` | 2 | - |
| `tests/test_kdtree.py` | 3 | - |
| `tests/test_knn.py` | 9 | - |
| `tests/test_loader.py` | 7 | - |
| `tests/test_nets.py` | 7 | - |
| `tests/test_prune.py` | 2 | - |
| `tests/test_repositories.py` | 2 | - |
| `tests/test_scaling_distance.py` | 7 | - |
| `tests/test_server.py` | 8 | - |
| `tests/test_wine_db.py` | 3 | - |
