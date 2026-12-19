# The finished project

Everything below was run with the code in [`solution/`](../solution) on the Olivetti faces
(AT&T Laboratories Cambridge).

## Run it

```bash
cd solution
pip install -r requirements.txt
python download_data.py                       # 400 photos + sample JPEGs in data/samples/
python -m pytest -q                           # 71 passed (+1 with the real faces)
python tune.py                                # optional: the grid of the proposal, ~35 s
python add_user.py admin admin training     # asks for the password
python train.py                               # ~2 s: the model, thresholds, bundles/current
python evaluate.py                            # the closed test photos - once, at the end
python make_cert.py                           # once: cert.pem + key.pem (openssl)
python add_user.py ryan operator
python add_user.py admin admin
python run_server.py                          # machine B - "model: none - deploy one"
python deploy.py admin                        # from machine A (asks for the password)
python run_camera.py                          # the entry station
python run_trainer.py                         # the training station window
```

## Results

**Test** (80 photos, 2 per person, never seen in training):

| Target from the proposal | Result |
|---|---|
| accuracy on 40 people >= 88% | **0.938** (0.932 ± 0.006 over 5 splits) |
| strangers rejected >= 80% with >= 85% of the known accepted | **0.96 / 0.88** (over 5 splits 0.86 ± 0.11 / 0.89 ± 0.05; the worst split 0.66) |
| power iteration vs numpy.linalg.eigh < 1e-6 | 8e-16 (first 20), 5e-7 (all 100) |
| gradient check < 1e-6 | yes |
| identification on the server < 200 ms (requirement < 100 ms) | 16 ms (the face detector is most of it) |
| your own face, 8 of 10 new photos | for you to measure - see [`ADD_YOUR_PHOTOS.md`](../ADD_YOUR_PHOTOS.md) |

| Model on the same 80 photos | Accuracy |
|---|---|
| random | 0.025 |
| 1-NN on raw pixels | 0.925 |
| 1-NN on 50 PCA numbers | 0.925 |
| scikit-learn LogisticRegression on the same numbers | 0.938 |
| **softmax from scratch, k = 50** | **0.938** |

Not a face: 40 noise pictures and 20 smooth ramps are all rejected; the reconstruction error
alone would miss the ramps (0.67). Through the whole path a known test JPEG gets its right name
85% of the time (4% not found by the detector, the rest Unknown or wrong).

## The entry station

A known person: the name, the confidence against its threshold, the error against its
threshold, and the face rebuilt from 50 numbers.

![known](screens/identify_known.png)

**This is person_01 - a person the model knows.** The confidence is 0.15, under 0.37, so the
answer is "Unknown person". This is the price of rejecting strangers: 12% of the known photos
are asked to try again.

![unknown](screens/identify_unknown.png)

A smooth ramp: the face detector finds no face.

![not a face](screens/identify_not_a_face.png)

![login](screens/login.png)

## The training station

The Train tab: settings, the live curves (early stopping kept epoch 34 of 64), the result and
deploy.

![train](screens/train.png)

The People tab: who the system knows, the consent and the validation accuracy per person. The
add buttons work only after the consent box is ticked.

![people](screens/people.png)

The Eigenfaces tab: the mean face, the first 16 eigenfaces and the variance kept.

![eigenfaces](screens/eigenfaces.png)

## The files

| Folder | Files | What |
|---|---|---|
| `ml/` | dataset, cropper, power_iteration, pca, classifier, softmax, nearest, callbacks, trainer, evaluator, reject, tuning, pipeline, bundle, identifier | the learning layer - no GUI, no sockets, no SQL |
| `data_access/` | db, repositories, people_store, schema.sql | all the SQL and the consented photos |
| `server/` | controller, id_server, auth | the identification server on machine B |
| `controllers/` | training, train_controller, camera_controller, id_client | between the windows and the rest |
| `views/` | style (colours and fonts), widgets, trainer_app, people_view, train_view, eigenfaces_view, camera_app | Tkinter only |
| `tests/` | 14 test files | pytest |
| root | config, download_data, add_user, add_person, tune, train, evaluate, check_own, make_cert, deploy, run_server, run_trainer, run_camera | scripts |
