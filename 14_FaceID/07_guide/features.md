# Every feature - what it does, how to use it, where it lives

For each feature: what the user does, what happens inside, the code, and the test that checks
it. Screenshots: [`06_solve/FINISHED.md`](../06_solve/FINISHED.md). How to start every program:
[`run_it.md`](run_it.md).

## The programs

| Program | Who uses it | Start it with |
|---|---|---|
| training (machine A) | the admin | `train.py`, `tune.py`, `evaluate.py`, or the window `run_trainer.py` |
| server (machine B) | nobody - it waits for clients | `python run_server.py` |
| entry station | the operator at the door | `python run_camera.py` |

On one computer, run them in separate terminals.

---

## One photo, step by step

| Step | What happens | Code | Test |
|---|---|---|---|
| check | at most 2 MB and a real JPEG, checked before decoding | `FaceCropper.decode` | `test_cropper.py`, `test_security.py` |
| cut | the face detector finds the biggest face; cut, grey, 64 x 64; none -> "not a face" | `FaceCropper.cut` | `test_cropper.py` |
| normalise | histogram equalisation, values 0..1, one row of 4,096 | `normalise` | `test_cropper.py` |
| project | minus the mean face, times the 50 eigenfaces -> 50 numbers | `PCA.project`, `coefficients` | `test_pca.py` |
| is it a face? | rebuild from the 50 numbers; an error over `t_face` -> not a face | `PCA.recon_error`, `RejectRule.decide` | `test_reject.py` |
| who? | softmax -> one probability per person | `SoftmaxClassifier.forward` | `test_softmax.py` |
| sure enough? | the best probability under `t_prob` -> "unknown" | `RejectRule.decide` | `test_reject.py` |
| all together | the same code on both machines | `Identifier.identify` | `test_identifier.py` |

## Training (machine A)

| Step | What happens | Code | Test |
|---|---|---|---|
| data | Olivetti + the people who signed; per person 6 train / 2 validation / 2 test | `ml/dataset.py`, `load_all` | `test_dataset.py` |
| eigenfaces | the Gram trick (N x N, not 4,096 x 4,096) and power iteration with deflation | `ml/pca.py`, `ml/power_iteration.py` | `test_pca.py`, `test_power_iteration.py` |
| softmax | from scratch: forward, cross-entropy + L2, backward, mini-batch step | `ml/softmax.py` | `test_softmax.py` |
| the loop | epochs; callbacks log every epoch and stop early, keeping the best weights | `ml/trainer.py`, `ml/callbacks.py` | `test_callbacks.py` |
| tuning | k x lr x lam on validation only | `ml/tuning.py`, `tune.py` | `test_tuning.py` |
| strangers | train without 10 people; choose `t_prob` on 5, measure on the other 5 | `strangers`, `choose_t_prob` | `test_tuning.py`, `test_reject.py` |
| bundle | 5 files (npy, npz, json) with a sha256 each, never pickle | `ml/bundle.py` | `test_bundle.py` |
| closed test | the targets, the baselines, numpy and scikit-learn as checks | `evaluate.py`, `ml/evaluator.py` | `test_reject.py` (the measures) |

---

## Command-line tools

| Command | What it does |
|---|---|
| `python download_data.py` | the Olivetti faces and 4 sample JPEGs |
| `python make_cert.py [ip]` | the server's certificate and key, once |
| `python add_user.py NAME [operator\|admin] [server\|training]` | a user with a salted PBKDF2 hash; asks for the password (8+ characters) |
| `python add_person.py NAME FOLDER --consent-signed` | a person from 10 JPEGs - only with a signed consent form |
| `python add_person.py NAME --delete` | the person and the photos together |
| `python deploy.py ADMIN [ip]` | sends `bundles/current` to the running server |
| `python check_own.py FOLDER NAME` | 10 new photos of you: at least 8 must be recognised |

---

## Server

One JSON line in, one JSON line out, over TLS. A session belongs to one connection: log in first.

| Request (`cmd`) | Who | What it does |
|---|---|---|
| `login` | everyone | name + password -> the role; 5 failures in a row lock the name for 15 minutes |
| `identify` | operator, admin | a JPEG in base64 -> the name / "unknown" / "not_a_face", the confidence, the reconstruction error, both thresholds, the rebuilt face; only the result is saved, never the image |
| `model` | operator, admin | the version, k, the people, the accuracies, the thresholds, the answers per day |
| `deploy` | admin | writes the files to a new folder, checks the sha256 and the sizes, then swaps under a lock; a bad bundle is refused and the old model stays |

Errors are `{"ok": false, "error": CODE, "message": TEXT}`; the connection stays open, except for
a line too big or not JSON:

| Code | When |
|---|---|
| `bad_request` | no `cmd`, an unknown one, or not JSON |
| `unauthorized` | not logged in, a wrong password, a locked name, or deploy by an operator |
| `no_model` | nothing deployed yet |
| `bad_image` | not base64, not a JPEG, or over 2 MB |
| `bad_bundle` | a deploy with a missing, extra or changed file |
| `too_large` | a line over 3 MB |
| `busy` | 20 clients are already connected |

Privacy and security, layer by layer: consent before any photo (the window, the command line, and
a `CHECK` in the database); deleting a person deletes the photos; the server keeps no image;
faces are not in git; TLS (the client checks the certificate); passwords with salt and PBKDF2
(200,000 rounds), the same time for a wrong name; the lock after 5 failures; roles; images
checked before decoding; SQL only with `?`; bundles without pickle, with a hash. Code: `server/`,
`data_access/`. Tests: `test_server.py`, `test_security.py`, `test_people.py`,
`test_repositories.py`, `test_reconnect.py`.

---

## The entry station (`run_camera.py`)

| Screen / control | What it does | Inside |
|---|---|---|
| Log in | server, name, password (Enter logs in) | `CameraApp.try_login` -> `CameraController.connect` -> `login`, `model` |
| the status bar | the server, the model, k, the people | `CameraApp.build` |
| camera picture | live every 100 ms when there is a camera | `CameraApp.live`, `CameraController.frame` |
| **Take photo** | sends the camera picture as a JPEG | `take` -> `identify_frame` |
| **Load file...** | sends a .jpg file (other files are refused) | `load` -> `identify_file` |
| the result | the name in green, "Unknown person" in amber, "Not a face" in red; the confidence bar; the numbers against the thresholds; the rebuilt face | `CameraApp.show` |
| after a quiet 10 seconds | the server closed the connection; the next photo opens a new one and logs in again by itself | `IdClient.send`, `IdClient.connect` |

## The training station (`run_trainer.py`)

| Screen / control | What it does | Inside |
|---|---|---|
| Log in | admins of the training database only | `TrainerApp.try_login` -> `TrainController.login` |
| **People** tab | the people, their source, photos, consent date and validation accuracy | `PeopleView.refresh` |
| the consent tick | the photo buttons work only after it | `PeopleView.update_buttons` |
| **Choose 10 photos...** / **Take 10 photos** | the face is cut out of each; 10 are needed | `faces_from_files`, `faces_from_camera`, `PeopleStore.add` |
| **Delete the selected person** | asks, then deletes the row and the photos (not the Olivetti people) | `PeopleView.delete`, `PeopleStore.delete` |
| **Train** tab | k, lr, lam; Train runs in a thread, the curves draw live, the button waits | `TrainView.train`, `start_training`, `LiveChart`, `poll` |
| the result | people, epochs, validation accuracy, strangers, the best per k | `TrainView.finished`, `compare_k` |
| **Deploy** | server, admin, password -> the version | `TrainView.deploy` -> `TrainController.deploy` |
| **Eigenfaces** tab | the mean face, 16 eigenfaces, the variance kept | `EigenfacesView.refresh` |

Tests: `test_controllers.py` (the controllers with fakes, the live chart), `test_server.py`.

---

## The databases

| File | Table | One row per | Written by |
|---|---|---|---|
| `faceid_training.db` | `users` | the training station's admins | `add_user.py ... training` |
| | `people` | person: source, photos, consent date | `add_person.py`, the People tab, `train.py` (the 40 Olivetti) |
| | `runs` | training: k, lr, lam, the accuracies, the stranger results | `train.py`, the Train tab, `evaluate.py` |
| | `epochs` | epoch of a run: the losses and the accuracy | `HistoryLogger` |
| `faceid_server.db` | `users` | user: salt, hash, role | `add_user.py` |
| | `login_attempts` | login try | `login` |
| | `requests` | identification: the result only | `identify` |

Look inside with "DB Browser for SQLite", or:

```bash
python -c "import sqlite3; print(sqlite3.connect('faceid_training.db').execute('select k, max(val_acc) from runs group by k').fetchall())"
```
