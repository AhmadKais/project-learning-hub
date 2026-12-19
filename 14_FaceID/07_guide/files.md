# Every file of FaceID

Made by `tools/make_files_map.py` from the code itself - so it is always up to date.
**given** = it is complete in `starter/`, read it and understand it (you will be asked about it).
**you - stage N** = it is empty in `starter/`; the step-by-step help is in [`06_solve/`](../06_solve/README.md).
The ready-made parts are explained in words in [`given_code.md`](given_code.md).

## The folders

| Folder | Files | What is in it |
|---|---|---|
| `./` | 13 | the programs you run, the settings, the one-time tools |
| `controllers/` | 5 | between the windows and the rest: the windows call only these |
| `data_access/` | 4 | the database: one class per table, SQL only here |
| `ml/` | 16 | the machine learning: data, features, models, training, measuring |
| `server/` | 4 | the TLS server: sockets, threads, the commands, logins and keys |
| `tests/` | 17 | the automatic tests (pytest) |
| `views/` | 8 | the windows (Tkinter): they show things and call a controller, nothing more |

## `./`

### `add_person.py` (29 lines) - given

Add a person from a folder of 10 JPEG photos - only with a signed consent form. python add_person.py NAME FOLDER --consent-signed python add_person.py NAME --delete

### `add_user.py` (24 lines) - given

Add a user: python add_user.py NAME [operator|admin] [server|training] It asks for the password - a password on the command line stays in the shell history.

### `check_own.py` (23 lines) - given

The proposal's test of your own face: 10 NEW photos, taken on another day. python check_own.py data/own_test/<your_name> <your_name>

### `config.py` (52 lines) - given

All the settings of FaceID in one place.

### `deploy.py` (19 lines) - given

Send bundles/current from machine A to the server: python deploy.py ADMIN [server-ip] (asks for the password)

### `download_data.py` (29 lines) - given

Download the Olivetti faces (AT&T Laboratories Cambridge, 400 photos of 40 people) and save a few JPEG samples to try the app with. python download_data.py

### `evaluate.py` (85 lines) - given

The closed test photos - run once at the end: python evaluate.py

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `line` | function | given | [explained here](given_code.md#evaluatepy) |

### `make_cert.py` (20 lines) - given

Make the server's self-signed certificate once: python make_cert.py [server-ip]

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `make_cert` | function | given | [explained here](given_code.md#make_certpy) |

### `run_camera.py` (6 lines) - given

The entry station (any computer with cert.pem): python run_camera.py

### `run_server.py` (24 lines) - given

Machine B: the identification server. python run_server.py [ip]

### `run_trainer.py` (8 lines) - given

Machine A: the training station window. python run_trainer.py First add an admin: python add_user.py admin admin training

### `train.py` (16 lines) - given

Machine A: train the deployed model and write bundles/current. python train.py

### `tune.py` (17 lines) - given

The grid of the proposal on the validation photos: python tune.py

## `controllers/`

### `controllers/__init__.py` (0 lines) - given

-

### `controllers/camera_controller.py` (45 lines) - **you write parts of it**

The entry station: log in to the server, send a photo, keep the answer.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `CameraController` | class | given | [explained here](given_code.md#controllerscamera_controllerpy) |
| `CameraController.__init__` | constructor | given | [explained here](given_code.md#controllerscamera_controllerpy) |
| `CameraController.connect` | function | given | [explained here](given_code.md#controllerscamera_controllerpy) |
| `CameraController.identify_file` | function | **you - stage 7** | Only .jpg / .jpeg files (ValueError otherwise); send the bytes to the server. |
| `CameraController.open_camera` | function | given | [explained here](given_code.md#controllerscamera_controllerpy) |
| `CameraController.frame` | function | given | [explained here](given_code.md#controllerscamera_controllerpy) |
| `CameraController.identify_frame` | function | given | [explained here](given_code.md#controllerscamera_controllerpy) |
| `CameraController.close` | function | given | [explained here](given_code.md#controllerscamera_controllerpy) |

### `controllers/id_client.py` (75 lines) - **you write parts of it**

The client side of the protocol: a TLS socket, one JSON line out, one line back.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `ServerError` | class | given | [explained here](given_code.md#controllersid_clientpy) |
| `IdClient` | class | given | [explained here](given_code.md#controllersid_clientpy) |
| `IdClient.__init__` | constructor | given | [explained here](given_code.md#controllersid_clientpy) |
| `IdClient.connect` | function | given | [explained here](given_code.md#controllersid_clientpy) |
| `IdClient.exchange` | function | given | [explained here](given_code.md#controllersid_clientpy) |
| `IdClient.send` | function | **you - stage 6b** | Exchange one JSON line (connect first if needed; connect() logs in again by itself). The server closes a quiet connection: an empty answer or an OSError -> close and try ONE more time. Still nothing -> ServerError("offline: ..."). Not ok -> ServerError("code: message"). |
| `IdClient.login` | function | given | [explained here](given_code.md#controllersid_clientpy) |
| `IdClient.identify` | function | given | [explained here](given_code.md#controllersid_clientpy) |
| `IdClient.model` | function | given | [explained here](given_code.md#controllersid_clientpy) |
| `IdClient.deploy` | function | given | [explained here](given_code.md#controllersid_clientpy) |
| `IdClient.close` | function | given | [explained here](given_code.md#controllersid_clientpy) |

### `controllers/train_controller.py` (108 lines) - **you write parts of it**

The training station (machine A): people, a training run in a thread, eigenfaces, deploy.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `LiveChart` | class | given | Sends every epoch to the screen through a queue (tkinter is not thread safe). |
| `LiveChart.__init__` | constructor | given | [explained here](given_code.md#controllerstrain_controllerpy) |
| `LiveChart.on_epoch_end` | function | given | [explained here](given_code.md#controllerstrain_controllerpy) |
| `TrainController` | class | given | [explained here](given_code.md#controllerstrain_controllerpy) |
| `TrainController.__init__` | constructor | given | [explained here](given_code.md#controllerstrain_controllerpy) |
| `TrainController.login` | function | given | [explained here](given_code.md#controllerstrain_controllerpy) |
| `TrainController.people_rows` | function | given | [explained here](given_code.md#controllerstrain_controllerpy) |
| `TrainController.faces_from_files` | function | **you - stage 7** | Read every file, decode and cut it with the cropper. A file without a face -> ValueError that names the file. |
| `TrainController.faces_from_camera` | function | given | [explained here](given_code.md#controllerstrain_controllerpy) |
| `TrainController.add_person` | function | given | [explained here](given_code.md#controllerstrain_controllerpy) |
| `TrainController.delete_person` | function | given | [explained here](given_code.md#controllerstrain_controllerpy) |
| `TrainController.start_training` | function | **you - stage 7** | In a thread: run_training with a LiveChart callback, keep the bundle and the per-person accuracy, then put ("done", meta, strangers) in the queue - or ("error", text). |
| `TrainController.compare_k` | function | given | [explained here](given_code.md#controllerstrain_controllerpy) |
| `TrainController.deploy` | function | given | [explained here](given_code.md#controllerstrain_controllerpy) |

### `controllers/training.py` (35 lines) - given

One training run of machine A: data, run row, bundle. Used by train.py and by the training window.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `olivetti_people` | function | given | The 40 Olivetti people are in the people table too (source olivetti, no consent needed). |
| `run_training` | function | given | [explained here](given_code.md#controllerstrainingpy) |
| `validation_by_person` | function | given | {name: validation accuracy} - who is recognised less well? |

## `data_access/`

### `data_access/__init__.py` (0 lines) - given

-

### `data_access/db.py` (26 lines) - given

Open the SQLite file with the settings we always want.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `Database` | class | given | [explained here](given_code.md#data_accessdbpy) |
| `Database.__init__` | constructor | given | [explained here](given_code.md#data_accessdbpy) |
| `Database.write` | function | given | [explained here](given_code.md#data_accessdbpy) |
| `Database.read` | function | given | [explained here](given_code.md#data_accessdbpy) |

### `data_access/people_store.py` (41 lines) - **you write parts of it**

Add and delete photographed people: photos on disk + a row in the database. Consent first.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `ConsentError` | class | given | [explained here](given_code.md#data_accesspeople_storepy) |
| `PeopleStore` | class | given | [explained here](given_code.md#data_accesspeople_storepy) |
| `PeopleStore.__init__` | constructor | given | [explained here](given_code.md#data_accesspeople_storepy) |
| `PeopleStore.add` | function | **you - stage 5** | faces = 10 grey 64 x 64 pictures (already cut by the FaceCropper). |
| `PeopleStore.delete` | function | **you - stage 5** | The photos and the row go together. The model must be trained again. |

### `data_access/repositories.py` (92 lines) - **you write parts of it**

All the SQL of the project. Every value goes in with ? - never inside the text.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `now` | function | given | [explained here](given_code.md#data_accessrepositoriespy) |
| `UserRepository` | class | given | [explained here](given_code.md#data_accessrepositoriespy) |
| `UserRepository.__init__` | constructor | given | [explained here](given_code.md#data_accessrepositoriespy) |
| `UserRepository.add` | function | given | [explained here](given_code.md#data_accessrepositoriespy) |
| `UserRepository.get` | function | given | [explained here](given_code.md#data_accessrepositoriespy) |
| `UserRepository.log_attempt` | function | given | [explained here](given_code.md#data_accessrepositoriespy) |
| `UserRepository.fails_since` | function | given | Failed tries after the last success, newer than `since`. |
| `PeopleRepository` | class | given | [explained here](given_code.md#data_accessrepositoriespy) |
| `PeopleRepository.__init__` | constructor | given | [explained here](given_code.md#data_accessrepositoriespy) |
| `PeopleRepository.add` | function | given | [explained here](given_code.md#data_accessrepositoriespy) |
| `PeopleRepository.all` | function | given | [explained here](given_code.md#data_accessrepositoriespy) |
| `PeopleRepository.names` | function | given | [explained here](given_code.md#data_accessrepositoriespy) |
| `PeopleRepository.delete` | function | given | [explained here](given_code.md#data_accessrepositoriespy) |
| `RunRepository` | class | given | [explained here](given_code.md#data_accessrepositoriespy) |
| `RunRepository.__init__` | constructor | given | [explained here](given_code.md#data_accessrepositoriespy) |
| `RunRepository.start` | function | given | [explained here](given_code.md#data_accessrepositoriespy) |
| `RunRepository.add_epoch` | function | given | [explained here](given_code.md#data_accessrepositoriespy) |
| `RunRepository.finish` | function | given | [explained here](given_code.md#data_accessrepositoriespy) |
| `RunRepository.epochs` | function | given | [explained here](given_code.md#data_accessrepositoriespy) |
| `RunRepository.compare_k` | function | **you - stage 6a** | The query of the proposal: the best validation accuracy for every k. |
| `RunRepository.delete` | function | given | [explained here](given_code.md#data_accessrepositoriespy) |
| `RequestRepository` | class | given | [explained here](given_code.md#data_accessrepositoriespy) |
| `RequestRepository.__init__` | constructor | given | [explained here](given_code.md#data_accessrepositoriespy) |
| `RequestRepository.add` | function | **you - stage 6a** | One row per identification: who asked, the result, confidence, error, model version, time. Never the image. |
| `RequestRepository.results_by_day` | function | **you - stage 6a** | How often each answer was given - 'unknown' too often means t_prob is too strict. |

## `ml/`

### `ml/__init__.py` (0 lines) - given

-

### `ml/bundle.py` (64 lines) - **you write parts of it**

The model package: npy / npz / json files with a sha256 of each. Never pickle.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `BundleError` | class | given | [explained here](given_code.md#mlbundlepy) |
| `sha256` | function | given | [explained here](given_code.md#mlbundlepy) |
| `Bundle` | class | given | [explained here](given_code.md#mlbundlepy) |
| `Bundle.__init__` | constructor | given | [explained here](given_code.md#mlbundlepy) |
| `Bundle.save` | function | **you - stage 6a** | mean.npy, faces.npy, W.npz (W, b, scale, values, total), thresholds.json (t_face, t_prob, names), then meta.json with the sha256 of each of the four files. |
| `Bundle.load` | function | **you - stage 6a** | Every file must exist; every sha256 must match (else BundleError). Load without pickle, build the PCA, the model and the rule, and check that the sizes fit together. |

### `ml/callbacks.py` (45 lines) - **you write parts of it**

Things the training loop tells after every epoch (Observer).

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `Callback` | class | given | [explained here](given_code.md#mlcallbackspy) |
| `Callback.on_epoch_end` | function | given | [explained here](given_code.md#mlcallbackspy) |
| `Callback.on_train_end` | function | given | [explained here](given_code.md#mlcallbackspy) |
| `EarlyStopping` | class | given | Stop when the validation loss did not get better for `patience` epochs; keep the best weights. |
| `EarlyStopping.__init__` | constructor | given | [explained here](given_code.md#mlcallbackspy) |
| `EarlyStopping.on_epoch_end` | function | **you - stage 3** | A smaller val_loss than ever: remember it, the epoch and a copy of the weights. Otherwise, after `patience` epochs without a better one: stop = True. |
| `EarlyStopping.on_train_end` | function | **you - stage 3** | Put the best weights back into the model. |
| `HistoryLogger` | class | given | Save every epoch in the database. |
| `HistoryLogger.__init__` | constructor | given | [explained here](given_code.md#mlcallbackspy) |
| `HistoryLogger.on_epoch_end` | function | given | [explained here](given_code.md#mlcallbackspy) |

### `ml/classifier.py` (15 lines) - given

What every classifier can do (Strategy).

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `Classifier` | class | given | [explained here](given_code.md#mlclassifierpy) |
| `Classifier.fit` | function | given | [explained here](given_code.md#mlclassifierpy) |
| `Classifier.predict_proba` | function | given | [explained here](given_code.md#mlclassifierpy) |
| `Classifier.predict` | function | given | [explained here](given_code.md#mlclassifierpy) |

### `ml/cropper.py` (74 lines) - **you write parts of it**

From a JPEG to the 64 x 64 face the model expects. OpenCV is used only here.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `ImageError` | class | given | [explained here](given_code.md#mlcropperpy) |
| `NoFace` | class | given | [explained here](given_code.md#mlcropperpy) |
| `FaceCropper` | class | given | [explained here](given_code.md#mlcropperpy) |
| `FaceCropper.__init__` | constructor | given | [explained here](given_code.md#mlcropperpy) |
| `FaceCropper.decode` | function | **you - stage 5** | Check the bytes BEFORE decoding: size, then the JPEG mark. |
| `FaceCropper.find_face` | function | given | The biggest face as (x, y, w, h), or None. |
| `FaceCropper.is_small_face` | function | **you - stage 5** | A small, already cut face: the detector needs a border around it and a bigger size. |
| `FaceCropper.cut` | function | **you - stage 5** | The 64 x 64 grey face. Every picture must contain a face - the first line of defence. |
| `FaceCropper.from_jpeg` | function | given | [explained here](given_code.md#mlcropperpy) |
| `normalise` | function | **you - stage 1** | Histogram equalisation, then values 0..1 in one row of 4096. |
| `to_jpeg` | function | given | A row of 4096 values 0..1 back to JPEG bytes. |

### `ml/dataset.py` (57 lines) - **you write parts of it**

Load the faces and split them per person.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `load_olivetti` | function | **you - stage 1** | X (N x 4096, values 0..1) and the name of each photo. |
| `load_consented` | function | given | The photos in consented/<name>/*.png (64 x 64 grey), only for the names the database allows. |
| `split_per_person` | function | **you - stage 1** | For each person: sizes[0] photos to train, sizes[1] to validation, the rest to test. |
| `choose_strangers` | function | **you - stage 1** | Pick people who will never be trained on: (validation strangers, test strangers). |
| `rows_of` | function | given | [explained here](given_code.md#mldatasetpy) |
| `labels` | function | **you - stage 1** | Numbers 0..K-1 for the known people, -1 for everyone else. |

### `ml/evaluator.py` (19 lines) - **you write parts of it**

How good is the model: accuracy, per person, known accepted and strangers rejected.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `accuracy` | function | **you - stage 4** | The share of equal answers. |
| `per_person` | function | **you - stage 4** | {name: accuracy} for every person in y. |
| `rejection_rates` | function | **you - stage 4** | (share of known photos accepted, share of stranger photos rejected). |

### `ml/identifier.py` (35 lines) - **you write parts of it**

One photo in, one answer out - the same steps on both machines (Facade).

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `Identifier` | class | given | [explained here](given_code.md#mlidentifierpy) |
| `Identifier.__init__` | constructor | given | [explained here](given_code.md#mlidentifierpy) |
| `Identifier.identify` | function | **you - stage 5** | x = one normalised face (4096 values 0..1). |
| `Identifier.identify_gray` | function | given | [explained here](given_code.md#mlidentifierpy) |
| `Identifier.identify_jpeg` | function | given | Raises ImageError for a file that is not a JPEG of at most 2 MB. |

### `ml/nearest.py` (23 lines) - **you write parts of it**

The baseline: the label of the closest training photo (1-NN).

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `NearestNeighbour` | class | given | [explained here](given_code.md#mlnearestpy) |
| `NearestNeighbour.__init__` | constructor | given | [explained here](given_code.md#mlnearestpy) |
| `NearestNeighbour.fit` | function | given | [explained here](given_code.md#mlnearestpy) |
| `NearestNeighbour.distances` | function | given | [explained here](given_code.md#mlnearestpy) |
| `NearestNeighbour.predict_proba` | function | **you - stage 3** | For every row: the training photo with the smallest distance; probability 1 for its person, 0 for the rest. |

### `ml/pca.py` (41 lines) - **you write parts of it**

PCA with the Gram trick: eigenfaces from an N x N matrix instead of 4096 x 4096.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `PCA` | class | given | [explained here](given_code.md#mlpcapy) |
| `PCA.__init__` | constructor | given | [explained here](given_code.md#mlpcapy) |
| `PCA.fit` | function | **you - stage 2** | mean of the train photos; A = X - mean; G = A @ A.T (N x N, small); the top k eigenvectors of G with top_eigen; faces = A.T @ vecs, each column divided by its length. Keep total = trace(G), and scale = the std of the train coefficients. |
| `PCA.project` | function | **you - stage 2** | (X - mean) @ faces: 4096 numbers -> k numbers. |
| `PCA.reconstruct` | function | **you - stage 2** | mean + Z @ faces.T: k numbers -> back to 4096. |
| `PCA.recon_error` | function | **you - stage 2** | Mean squared distance between each photo and its rebuilt copy. |
| `PCA.coefficients` | function | **you - stage 2** | The k numbers the classifier sees, each with std 1 on train. |
| `PCA.explained` | function | **you - stage 2** | Share of the variance kept by the first 1, 2 ... k components. |

### `ml/pipeline.py` (59 lines) - **you write parts of it**

The whole training of machine A: data, tuning result, strangers, thresholds, bundle.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `load_all` | function | given | Olivetti + the consented people that the database allows (None = all on disk). |
| `strangers` | function | **you - stage 4** | Train WITHOUT 10 people. Choose t_prob on 5 of them, measure on the other 5. |
| `train_final` | function | given | The model that is deployed: all the people, thresholds from the stranger test. |

### `ml/power_iteration.py` (27 lines) - **you write parts of it**

The biggest eigenvalues of a symmetric matrix, one by one (power iteration + deflation).

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `top_eigen` | function | **you - stage 2** | Return (values, vectors) - vectors are the columns, biggest value first. |

### `ml/reject.py` (36 lines) - **you write parts of it**

Two questions in a fixed order: is it a face at all? do I know this person?

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `choose_t_face` | function | **you - stage 4** | The face threshold: `factor` times the largest error of a real validation face. |
| `choose_t_prob` | function | **you - stage 4** | The threshold that rejects the most strangers while keeping min_accepted of the known. |
| `RejectRule` | class | given | [explained here](given_code.md#mlrejectpy) |
| `RejectRule.__init__` | constructor | given | [explained here](given_code.md#mlrejectpy) |
| `RejectRule.decide` | function | **you - stage 4** | p = the softmax probabilities of one photo. Returns (result, confidence). |

### `ml/softmax.py` (66 lines) - **you write parts of it**

Softmax regression from scratch: forward, loss, backward, step.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `softmax` | function | **you - stage 3** | Subtract the biggest score of each row first (so exp never overflows), then exp and divide by the row sum. |
| `SoftmaxClassifier` | class | given | [explained here](given_code.md#mlsoftmaxpy) |
| `SoftmaxClassifier.__init__` | constructor | given | [explained here](given_code.md#mlsoftmaxpy) |
| `SoftmaxClassifier.start` | function | given | [explained here](given_code.md#mlsoftmaxpy) |
| `SoftmaxClassifier.forward` | function | **you - stage 3** | softmax(Z @ W + b). |
| `SoftmaxClassifier.predict_proba` | function | given | [explained here](given_code.md#mlsoftmaxpy) |
| `SoftmaxClassifier.cross_entropy` | function | **you - stage 3** | -mean of log(the probability given to the right person). Add 1e-12 inside the log. |
| `SoftmaxClassifier.loss` | function | **you - stage 3** | cross_entropy + lam / 2 * sum(W squared). |
| `SoftmaxClassifier.backward` | function | **you - stage 3** | g = forward(Z); subtract 1 at the right person of every row; divide by N. dW = Z.T @ g + lam * W, db = the column sums of g. |
| `SoftmaxClassifier.step` | function | **you - stage 3** | W -= lr * dW, b -= lr * db. |
| `SoftmaxClassifier.train_epoch` | function | **you - stage 3** | Shuffle the rows; for every batch of `batch` rows: backward, then step. |
| `SoftmaxClassifier.fit` | function | given | [explained here](given_code.md#mlsoftmaxpy) |
| `SoftmaxClassifier.get_weights` | function | given | [explained here](given_code.md#mlsoftmaxpy) |
| `SoftmaxClassifier.set_weights` | function | given | [explained here](given_code.md#mlsoftmaxpy) |

### `ml/trainer.py` (28 lines) - **you write parts of it**

The training loop. It knows nothing about screens or databases - the callbacks do.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `Trainer` | class | given | [explained here](given_code.md#mltrainerpy) |
| `Trainer.__init__` | constructor | given | [explained here](given_code.md#mltrainerpy) |
| `Trainer.fit` | function | **you - stage 3** | Train and return the history: one dict per epoch. |

### `ml/tuning.py` (30 lines) - **you write parts of it**

The grid of the proposal: k x learning rate x L2, judged on validation only.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `train_one` | function | **you - stage 4** | PCA on train, softmax on its coefficients. Returns (pca, model, history, stopper). |
| `grid_search` | function | **you - stage 4** | One row per setting, best validation accuracy first. |

## `server/`

### `server/__init__.py` (0 lines) - given

-

### `server/auth.py` (21 lines) - **you write parts of it**

Passwords: a random salt and PBKDF2 from the standard library.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `hash_password` | function | **you - stage 6a** | A random salt (16 bytes in hex) unless one is given; PBKDF2-SHA256 with ROUNDS rounds. Return (salt, digest in hex). |
| `check_password` | function | **you - stage 6a** | user = a row of the users table, or None (then a dummy check, so it takes the same time). |

### `server/controller.py` (105 lines) - **you write parts of it**

Turn one request into one answer. No sockets here - the server only moves the lines.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `error` | function | given | [explained here](given_code.md#servercontrollerpy) |
| `IdController` | class | given | [explained here](given_code.md#servercontrollerpy) |
| `IdController.__init__` | constructor | given | [explained here](given_code.md#servercontrollerpy) |
| `IdController.handle` | function | **you - stage 6b** | No cmd -> bad_request. login is open; everything else needs a logged-in session. identify, model; deploy only for an admin. An unknown cmd -> bad_request. |
| `IdController.login` | function | given | [explained here](given_code.md#servercontrollerpy) |
| `IdController.identify` | function | **you - stage 6b** | No model -> no_model. Decode the base64 (validate=True) and identify the JPEG; bad base64 or a bad image -> bad_image. Save the result in requests (not the image). Send the rebuilt face as base64. |
| `IdController.model` | function | given | [explained here](given_code.md#servercontrollerpy) |
| `IdController.deploy` | function | **you - stage 6b** | Write the files to a new folder, check them, and only then switch. |

### `server/id_server.py` (68 lines) - **you write parts of it**

The identification server on machine B: TCP + TLS, one thread per client, one JSON line per message.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `IdServer` | class | given | [explained here](given_code.md#serverid_serverpy) |
| `IdServer.__init__` | constructor | given | [explained here](given_code.md#serverid_serverpy) |
| `IdServer.send` | function | given | [explained here](given_code.md#serverid_serverpy) |
| `IdServer.serve_client` | function | **you - stage 6b** | Read one line at a time, at most MAX_LINE + 1 bytes. Too long -> too_large and close. Not JSON -> bad_request and close. Otherwise send the controller's answer; one session dict per connection. |
| `IdServer.client_thread` | function | given | [explained here](given_code.md#serverid_serverpy) |
| `IdServer.start` | function | given | [explained here](given_code.md#serverid_serverpy) |
| `IdServer.serve_forever` | function | given | [explained here](given_code.md#serverid_serverpy) |
| `IdServer.close` | function | given | [explained here](given_code.md#serverid_serverpy) |

## `views/`

### `views/__init__.py` (0 lines) - given

-

### `views/camera_app.py` (116 lines) - given

The entry station (the operator): log in to the server, take or load a photo, see the answer.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `CameraApp` | class | given | [explained here](given_code.md#viewscamera_apppy) |
| `CameraApp.__init__` | constructor | given | [explained here](given_code.md#viewscamera_apppy) |
| `CameraApp.try_login` | function | given | [explained here](given_code.md#viewscamera_apppy) |
| `CameraApp.build` | function | given | [explained here](given_code.md#viewscamera_apppy) |
| `CameraApp.live` | function | given | [explained here](given_code.md#viewscamera_apppy) |
| `CameraApp.show_sent` | function | given | [explained here](given_code.md#viewscamera_apppy) |
| `CameraApp.take` | function | given | [explained here](given_code.md#viewscamera_apppy) |
| `CameraApp.load` | function | given | [explained here](given_code.md#viewscamera_apppy) |
| `CameraApp.run` | function | given | [explained here](given_code.md#viewscamera_apppy) |
| `CameraApp.show` | function | given | [explained here](given_code.md#viewscamera_apppy) |
| `CameraApp.show_error` | function | given | [explained here](given_code.md#viewscamera_apppy) |
| `CameraApp.quit_app` | function | given | [explained here](given_code.md#viewscamera_apppy) |

### `views/eigenfaces_view.py` (42 lines) - given

The Eigenfaces tab: what the model sees - the mean face, the first 16 eigenfaces, the variance.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `EigenfacesView` | class | given | [explained here](given_code.md#viewseigenfaces_viewpy) |
| `EigenfacesView.__init__` | constructor | given | [explained here](given_code.md#viewseigenfaces_viewpy) |
| `EigenfacesView.refresh` | function | given | [explained here](given_code.md#viewseigenfaces_viewpy) |

### `views/people_view.py` (70 lines) - given

The People tab: who the system knows, with consent - add and delete.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `PeopleView` | class | given | [explained here](given_code.md#viewspeople_viewpy) |
| `PeopleView.__init__` | constructor | given | [explained here](given_code.md#viewspeople_viewpy) |
| `PeopleView.update_buttons` | function | given | [explained here](given_code.md#viewspeople_viewpy) |
| `PeopleView.refresh` | function | given | [explained here](given_code.md#viewspeople_viewpy) |
| `PeopleView.add` | function | given | [explained here](given_code.md#viewspeople_viewpy) |
| `PeopleView.add_files` | function | given | [explained here](given_code.md#viewspeople_viewpy) |
| `PeopleView.add_camera` | function | given | [explained here](given_code.md#viewspeople_viewpy) |
| `PeopleView.delete` | function | given | [explained here](given_code.md#viewspeople_viewpy) |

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

### `views/train_view.py` (99 lines) - given

The Train tab: settings, live curves, the result, and deploy to machine B.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `TrainView` | class | given | [explained here](given_code.md#viewstrain_viewpy) |
| `TrainView.__init__` | constructor | given | [explained here](given_code.md#viewstrain_viewpy) |
| `TrainView.train` | function | given | [explained here](given_code.md#viewstrain_viewpy) |
| `TrainView.draw` | function | given | [explained here](given_code.md#viewstrain_viewpy) |
| `TrainView.poll` | function | given | [explained here](given_code.md#viewstrain_viewpy) |
| `TrainView.finished` | function | given | [explained here](given_code.md#viewstrain_viewpy) |
| `TrainView.deploy` | function | given | [explained here](given_code.md#viewstrain_viewpy) |

### `views/trainer_app.py` (40 lines) - given

The training station window (machine A): log in, then People | Train | Eigenfaces.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `TrainerApp` | class | given | [explained here](given_code.md#viewstrainer_apppy) |
| `TrainerApp.__init__` | constructor | given | [explained here](given_code.md#viewstrainer_apppy) |
| `TrainerApp.try_login` | function | given | [explained here](given_code.md#viewstrainer_apppy) |
| `TrainerApp.after_training` | function | given | [explained here](given_code.md#viewstrainer_apppy) |

### `views/widgets.py` (42 lines) - given

Small pieces both windows use: numpy picture -> Tk picture, and a login box.

| Name | Kind | Who writes it | What it does |
|---|---|---|---|
| `to_photo` | function | given | A grey (h x w) or colour (h x w x 3, BGR) uint8 array as a Tk PhotoImage (through PNG). |
| `LoginBox` | class | given | Name, password (and a server when `host` is given). on_login(values) returns an error text or None. |
| `LoginBox.__init__` | constructor | given | [explained here](given_code.md#viewswidgetspy) |
| `LoginBox.submit` | function | given | [explained here](given_code.md#viewswidgetspy) |

## The tests

| File | Tests | What it checks |
|---|---|---|
| `tests/conftest.py` | 0 | Small made-up faces, so the tests run in seconds and without downloading anything. |
| `tests/test_bundle.py` | 4 | - |
| `tests/test_callbacks.py` | 3 | - |
| `tests/test_controllers.py` | 4 | - |
| `tests/test_cropper.py` | 5 | - |
| `tests/test_dataset.py` | 7 | - |
| `tests/test_identifier.py` | 5 | - |
| `tests/test_pca.py` | 5 | - |
| `tests/test_people.py` | 5 | - |
| `tests/test_power_iteration.py` | 4 | - |
| `tests/test_reconnect.py` | 1 | The server closes a quiet connection. The client opens a new one and logs in again by itself. |
| `tests/test_reject.py` | 6 | - |
| `tests/test_repositories.py` | 4 | - |
| `tests/test_security.py` | 5 | - |
| `tests/test_server.py` | 8 | - |
| `tests/test_softmax.py` | 5 | - |
| `tests/test_tuning.py` | 3 | - |
