# The ready-made code, explained

`starter/` has every file of the project. The important functions are empty and you write them
stage by stage ([`06_solve/`](../06_solve/README.md) explains each one). **Everything else is
given** - and it is still your project: the examiner can point at any line and ask "what does
this do?". This page explains all of it, file by file.

The full list of files and functions, with who writes what: [`files.md`](files.md).

## How the parts talk to each other

```
 training station (machine A)            server (machine B)                    entry station
 train.py, tune.py, evaluate.py          run_server.py                         run_camera.py
 run_trainer.py (TrainerApp)               IdServer (server/id_server.py)        CameraApp (views/)
   People | Train | Eigenfaces               | one thread per client               |
   TrainController                          IdController (server/controller.py)  CameraController
     run_training -> ml/pipeline              |  login (server/auth.py)              |
     -> bundles/current                       |  Identifier (ml/identifier.py)     IdClient
   deploy (admin) --- TLS ------------->    deploy: check -> bundles/server        |
                                             |   <--- TLS, one JSON line each way --+
   faceid_training.db                       faceid_server.db
   (users, people, runs, epochs)            (users, login_attempts, requests)
```

"Machine A" and "machine B" are **programs**, each with its own database file. On one computer
you run them in separate terminals - this is how the project is checked. A second computer is
optional.

The rule behind the folders (MVC + layers): a window (`views/`) only shows things and calls its
controller; the controllers talk to the server or to `ml/`; only `data_access/` writes SQL; only
`server/` listens on a socket; `ml/` knows nothing about any of them, and only
`ml/cropper.py` uses OpenCV for pictures.

---

## The programs you run (the project folder)

### `config.py`
Every setting in one place. The data (`OLIVETTI`, `CONSENTED` - the photos of people who signed,
`SAMPLES`), `BUNDLE_DIR` (`bundles/current`, where machine A writes) and `SERVER_BUNDLE`
(`bundles/server`, what machine B loads), the two databases, the certificate. `SEED`, `SIZE` 64,
`SPLIT` (6 / 2 / 2 photos per person), `MODEL_VERSION`. PCA (`K` 50, `POWER_TOL`,
`POWER_MAX_ITER`), the softmax (`LR` 1.0, `LAM` 0.01, `EPOCHS` 500, `BATCH` 60, `PATIENCE` 30 -
the values `tune.py` chose), the grid (`K_GRID`, `LR_GRID`, `LAM_GRID`). The strangers
(`STRANGERS_VAL` and `STRANGERS_TEST` - 5 + 5 people kept out of training to choose and test the
thresholds), `MIN_KNOWN_ACCEPTED` 0.90, `FACE_ERROR_FACTOR` 2. The server: `HOST`, `PORT` 5080,
`MAX_IMAGE` 2 MB, `MAX_LINE` 3 MB (the JPEG in base64), `TIMEOUT` 10 s, `MAX_CLIENTS` 20,
`MAX_FAILS` 5 and `LOCK_MINUTES` 15.

### `download_data.py`
Downloads the Olivetti faces (400 photos of 40 people) with scikit-learn, saves them as
`data/olivetti/faces.npz`, and writes 4 sample JPEGs to `data/samples/`: test photos of two people
and two pictures that are not faces. The faces are not in the repository - everyone downloads
them.

### `tune.py`
The grid of the proposal (k x learning rate x L2) on the validation photos, about 35 seconds;
prints one row per setting, best first.

### `train.py`
Machine A: `run_training` with the settings of `config.py` - about 2 seconds. Prints the people,
the epochs, the validation accuracy, the two thresholds and the stranger results, and writes
`bundles/current`.

### `evaluate.py`
The closed test photos - run once, at the end. Our softmax against 1-NN (in PCA space and on raw
pixels), chance and scikit-learn; the hardest people; the strangers; "not a face" on 40 noise
pictures and 20 ramps; the whole path on real JPEGs and its time; our power iteration against
numpy's `eigh`. Each target says OK or MISSED, and the test result goes into the run's row.

### `check_own.py`
The proposal's test of your own face: 10 new photos taken on another day; prints the answer for
each and "N of 10 recognised (target: at least 8)". See [`ADD_YOUR_PHOTOS.md`](../ADD_YOUR_PHOTOS.md).

### `add_person.py`
`python add_person.py NAME FOLDER --consent-signed` cuts the face out of 10 JPEGs and adds the
person - without `--consent-signed` it refuses. `python add_person.py NAME --delete` deletes the
person and the photos (the Olivetti people cannot be deleted - they are the dataset).

### `add_user.py`
`python add_user.py NAME [operator|admin] [server|training]`: asks for the password (at least 8
characters; never on the command line - it would stay in the shell history) and stores a salted
hash. `training` puts the user in the training database (the training station's admin).

### `deploy.py`
`python deploy.py ADMIN [server-ip]`: asks for the password, logs in and sends `bundles/current`.
Prints the version the server now uses, or "deploy failed: ...".

### `run_server.py`, `run_camera.py`, `run_trainer.py`
`run_server.py [ip]` (the IP only for two computers) stops without a certificate, builds the
repositories and the `IdController` and starts the `IdServer`. `run_camera.py` opens the entry
station, `run_trainer.py` the training station.

### `make_cert.py`
`make_cert` runs `openssl` once to make `cert.pem` (public, every client checks the server with
it) and `key.pem` (secret, stays on the server). On Windows openssl comes with Git.

---

## `ml/` - the machine learning (no windows, no sockets, no SQL)

### `ml/dataset.py`
`load_consented` reads the photos of the people who signed (`consented/<name>/*.png`); `rows_of`
gives the rows of some people. You write `load_olivetti`, `split_per_person`, `choose_strangers`
and `labels`.

### `ml/cropper.py`
`ImageError` (not a JPEG, or too big) and `NoFace`. `CASCADE` is OpenCV's ready-made face
detector (Haar). `FaceCropper` keeps the size, the byte limit and the detector; `find_face` gives
the biggest face found; `from_jpeg` is the whole path from bytes to 4,096 numbers; `to_jpeg`
turns 4,096 numbers back into a JPEG. You write `decode`, `is_small_face`, `cut` and `normalise`.

### `ml/power_iteration.py`
You write `top_eigen` (power iteration with deflation).

### `ml/pca.py`
`PCA` keeps k and the power iteration settings. You write `fit` (the Gram trick), `project`,
`reconstruct`, `recon_error`, `coefficients` and `explained`.

### `ml/classifier.py`
`Classifier` - the face every model shares (`fit`, `predict_proba`, and `predict` = the most
likely person). The Strategy pattern: softmax and 1-NN can replace each other.

### `ml/softmax.py`
`SoftmaxClassifier` keeps the number of people, lr, lam, the batch and a random generator;
`start` makes small random weights; `predict_proba`; `fit` runs epochs (without callbacks);
`get_weights` / `set_weights` (copies, so early stopping can keep the best). You write `softmax`,
`forward`, `cross_entropy`, `loss`, `backward`, `step` and `train_epoch`.

### `ml/nearest.py`
`NearestNeighbour` - the baseline: `fit` keeps the training photos, `distances` measures to all
of them. You write `predict_proba`.

### `ml/callbacks.py`
The Observer pattern: the training loop calls every `Callback` after each epoch and at the end
(`stop` asks it to stop). `HistoryLogger` saves every epoch in the database. You write
`EarlyStopping.on_epoch_end` and `on_train_end`.

### `ml/trainer.py`
`Trainer` keeps the model, the callbacks and the number of epochs. You write `fit` (the loop).

### `ml/tuning.py`
You write `train_one` (PCA on train, softmax on its coefficients) and `grid_search`.

### `ml/evaluator.py`
You write `accuracy`, `per_person` and `rejection_rates`.

### `ml/reject.py`
`RejectRule` keeps the two thresholds. You write `choose_t_face`, `choose_t_prob` and `decide`.

### `ml/pipeline.py`
`load_all` - Olivetti plus the consented people the database allows (a deleted person's photos
are never used). `train_final` - the model that is deployed: all the people, the thresholds from
the stranger test, a new version name, the bundle. You write `strangers`.

### `ml/identifier.py`
The Facade: one photo in, one answer out, the same on both machines. `identify_gray` cuts the
face (no face -> "not_a_face" with the reason); `identify_jpeg` decodes first. You write
`identify`.

### `ml/bundle.py`
A bundle is `mean.npy`, `faces.npy`, `W.npz`, `thresholds.json` and `meta.json` with the sha256 of
each - never pickle (unpickling a file can run any code in it). `FILES`, `BundleError`, `sha256`;
`Bundle` holds the PCA, the model, the reject rule, the names and the meta. You write `save` and
`load`.

---

## `data_access/` - the only place with SQL

### `data_access/schema.sql`
One schema for both machines; each uses the tables it needs. `users` (name, salt, password hash,
role), `login_attempts` (every try - for the lock), `people` (a photographed person only with a
consent date - a `CHECK` enforces it), `runs` and `epochs` (every training and every epoch),
`requests` (the result of every identification - never the image).

### `data_access/db.py`
`Database` opens the file with `check_same_thread=False` (the server's threads share it) and a
lock, rows that act like dicts, `foreign_keys = ON`, WAL and synchronous NORMAL. `write` and
`read`.

### `data_access/repositories.py`
`now`. `UserRepository`: `add`, `get`, `log_attempt`, `fails_since` (failed tries after the last
success - the lock). `PeopleRepository`: `add`, `all`, `names`, `delete`. `RunRepository`: `start`,
`add_epoch`, `finish`, `epochs`, `delete`. You write `RunRepository.compare_k`,
`RequestRepository.add` and `results_by_day`.

### `data_access/people_store.py`
A person is photos on disk plus a row - they are added and deleted together. `PHOTOS` 10, `NAME`
(lowercase letters, digits and _), `ConsentError`. You write `PeopleStore.add` and `delete`.

---

## `server/` - machine B

### `server/auth.py`
`ROUNDS` 200,000 - PBKDF2 is slow on purpose, so guessing passwords is slow too. You write
`hash_password` and `check_password`.

### `server/controller.py`
`error` is the shape of every error answer. `IdController` loads the server's bundle at the start
(none yet is fine). `login` refuses a name with 5 failures in 15 minutes, checks the password,
logs the try and keeps the user in the session. `model` gives the version, k, the people, the
accuracies, the thresholds and the answers per day. You write `handle`, `identify` and `deploy`.

### `server/id_server.py`
`IdServer` loads the certificate into a TLS context; `slots` allows 20 clients. `send` writes one
JSON line. `client_thread`: the 10 s timeout, the TLS handshake, "busy" when all slots are taken,
and it always closes. `start`, `serve_forever` (one thread per client), `close`. You write
`serve_client` (one session per connection).

---

## `controllers/` - between the windows and the rest

### `controllers/id_client.py`
`ServerError`. `IdClient` checks the server's certificate with `cert.pem`; `connect` opens TLS and
logs in again when it is a new connection (the session belongs to the connection); `exchange`
sends one line and reads one; `login` keeps the login message only in memory; `identify` sends the
JPEG in base64 and turns the rebuilt face back into a picture; `model`; `deploy` sends the bundle's
files; `close`. You write `send` (one new connection when the server closed a quiet one; an error
answer -> `ServerError`).

### `controllers/camera_controller.py`
`CameraController`: `connect` (log in, then ask for the model), `open_camera`, `frame`,
`identify_frame` (the camera picture as JPEG), `close`. You write `identify_file` (only .jpg).

### `controllers/training.py`
`olivetti_people` puts the 40 Olivetti people in the people table; `run_training` - one training
run for `train.py` and the window: data, a run row, the bundle, the results;
`validation_by_person` - who is recognised less well.

### `controllers/train_controller.py`
`LiveChart` sends every epoch to the window through a queue (tkinter is not thread safe).
`TrainController` keeps the repositories, the store, the cropper, the queue and the last bundle.
`login` (admins only), `people_rows`, `faces_from_camera` (10 photos with a face, a little apart),
`add_person`, `delete_person`, `compare_k`, `deploy`. You write `faces_from_files` and
`start_training` (the thread).

---

## `views/` - the two windows

### `views/style.py`
The look of both windows. The colours are the lines at the top (`MAIN` dark cyan, `GOOD` green
for a known person, `BAD` red for not a face, `CHART`) - change them to make the project yours.
`fonts` makes named fonts (`Title`, `Big`, `Large` ...) kept in `root.fonts` (otherwise Python
deletes them and Tk forgets them). `theme` sets the ttk "clam" theme in these colours, with
`Accent.TButton` for the main button. `plain_tk` gives plain tk widgets the same colours. `charts`
sets matplotlib's colours. `apply` does it all and draws the title bar; `status_bar` adds the
bottom line.

### `views/widgets.py`
`to_photo` turns a numpy picture into a Tk picture (through PNG). `LoginBox` - name, password
(and a server for the entry station); `submit` calls the window and shows its error text.

### `views/camera_app.py`
`CameraApp` - the entry station. `WORDS` (the colours of "Unknown person" and "Not a face").
`try_login`, `build` (the camera on the left, the result on the right), `live` (the camera
picture every 100 ms, when there is a camera), `show_sent`, `take`, `load` (a JPEG file), `run`
(any error is shown, not thrown), `show` (the name, the confidence bar, the numbers against the
thresholds, the rebuilt face), `show_error`, `quit_app`.

### `views/trainer_app.py`
`TrainerApp` - the training station: an admin log in, then the People, Train and Eigenfaces tabs;
`after_training` refreshes People and Eigenfaces.

### `views/people_view.py`
`PeopleView`: the table (name, source, photos, consent date, validation accuracy); the photo
buttons work only after "the consent form is signed" is ticked (`update_buttons`); `refresh`,
`add`, `add_files`, `add_camera`, `delete` (asks first; the Olivetti people cannot be deleted).

### `views/train_view.py`
`TrainView`: k, lr and lam; Train starts the thread and disables the button; `poll` reads the
queue every 300 ms and `draw` plots the loss and accuracy live; `finished` shows the result and
the best validation accuracy per k; the deploy box (`deploy`).

### `views/eigenfaces_view.py`
`EigenfacesView`: the mean face, the first 16 eigenfaces and how much variance k keeps; `refresh`
after every training.

---

## `data/`

`olivetti/faces.npz` and `samples/` are made by `download_data.py`; `consented/` holds the
people you add. None of them is in git - faces are personal data.

## `tests/`

73 tests (+1 that needs the real faces), `python -m pytest -q`. `conftest.py`: `make_faces` /
`faces` (small made-up "faces" of soft blobs, so no download is needed), `FakeCropper` (the real
detector cannot see made-up faces), `cfg` (the settings with every file in a temporary folder),
`small_bundle`. Each test file checks one part; [`04_build/`](../04_build/README.md) says which
stage turns which test green.
