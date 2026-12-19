# Every feature - what it does, how to use it, where it lives

For each feature: what the user does, what happens inside, the code, and the test that checks
it. Screenshots: [`06_solve/FINISHED.md`](../06_solve/FINISHED.md). How to start every program:
[`run_it.md`](run_it.md).

## The programs

| Program | Who uses it | Start it with |
|---|---|---|
| training (machine A) | the data person | `import_data.py`, `analyse.py`, `evaluate.py`, `train.py` |
| approvals (machine A) | the admin | `approve_wines.py fetch / list / approve` |
| server (machine B) | nobody - it waits for clients | `python run_server.py` |
| the lab app | the lab workers | `python run_client.py` |

On one computer, run them in separate terminals.

---

## Training (machine A)

| Step | What happens | Code | Test |
|---|---|---|---|
| import | both UCI files, every row checked against `RANGES`, red and white joined, 1,177 exact copies marked so they never enter a split | `ml/loader.py`, `import_data.py` | `test_loader.py`, `test_wine_db.py` |
| look | grades of red and white, means, correlations, 3 pictures | `ml/analysis.py`, `analyse.py` | `test_analysis.py` |
| scale | z-score or min-max, learned on the training part only | `ml/scaler.py` | `test_scaling_distance.py` |
| distance | weighted Minkowski (p = 1 or 2), kept as its p-th power | `ml/metrics.py` | `test_scaling_distance.py` |
| k-NN | closer wines vote louder, alpha lifts rare grades; the 5 neighbours explain the answer | `ml/knn.py`, `ml/index.py` | `test_knn.py` |
| k-d tree | a faster search that must find exactly the same neighbours | `ml/kdtree.py`, `ml/prune.py` | `test_kdtree.py`, `test_prune.py` |
| tune | scaling x p x alpha x k with inner CV; stop the k sweep after 3 without a better score | `ml/tuning.py`, `ml/fold_distances.py` | `test_folds_distances.py` |
| weights | one weight per feature, coordinate search x 0 / 0.5 / 1.5 / 2 | `ml/weights.py` | `test_callbacks_weights.py` |
| baselines and nets | majority, centroid, softmax and a small network with momentum, class weights, dropout, early stopping | `ml/baselines.py`, `ml/softmax.py`, `ml/mlp.py`, `ml/netfit.py` | `test_nets.py` |
| nested CV | 5 outer x 5 inner folds; the outer test fold never touches scaling, tuning or weights | `ml/evaluation.py`, `evaluate.py` | `test_evaluation.py` |
| bundle | 4 JSON files with a sha256 each and the features in order | `ml/bundle.py`, `train.py` | `test_bundle_grading.py` |

---

## Command-line tools

| Command | What it does |
|---|---|
| `python make_cert.py [ip]` | the server's certificate and key, once |
| `python add_key.py NAME [lab\|admin]` | a new key, printed once; only its sha256 is stored; replaces that name's old key |
| `python deploy.py [ip]` | sends `bundles/current` to the running server with the admin key |
| `python approve_wines.py fetch [ip]` | takes the wines waiting on the server (admin key) |
| `python approve_wines.py list` | shows them, with a warning when the neighbours disagree |
| `python approve_wines.py approve ID ...` | lets `train.py` learn from them |

---

## Server

One JSON line in, one JSON line out, over TLS. Every message carries the access key.

| Request (`cmd`) | Key | What it does |
|---|---|---|
| `grade` | lab | the 12 values checked -> the grade, how sure, the 5 nearest wines with their values and distances, the version; saved for history |
| `history` | lab | my last 50 gradings |
| `add_wine` | lab | a new wine and its tasting score (0..10) -> waits for the admin; `flagged` when its 5 nearest wines mostly have another grade |
| `model_info` | lab | the version, the settings, the weights, the results |
| `pending` | admin | hands the waiting wines over, once |
| `deploy` | admin, from `DEPLOY_FROM` only | writes the bundle to a new folder, checks every file and its sha256, then swaps it under a lock; a bad bundle is refused and the old model stays |

Errors are `{"status": "error", "error": CODE, "message": TEXT}`; the connection stays open,
except for a line too big or not JSON:

| Code | When |
|---|---|
| `bad_request` | an unknown command, or the line is not JSON |
| `bad_key` | an unknown key |
| `forbidden` | an admin command with a lab key, or a deploy from another computer |
| `no_model` | nothing deployed yet |
| `bad_input` | a missing or bad lab value, a quality outside 0..10, a broken bundle |
| `too_large` | a line over 2 MB |
| `slow_down` | more than 20 messages in one second |
| `busy` | 20 clients are already connected |

Security, layer by layer: TLS (the client checks the certificate); keys stored only as sha256; a
role per command and deploy only from the training station; every value checked against its
range (and again by `CHECK` in the database); SQL only with `?`; 2 MB lines, 20 a second, 30 s
timeout, 20 clients; JSON bundles with a hash, never pickle; new wines learned from only after a
person approves them. Code: `server/`. Tests: `test_server.py`, `test_repositories.py`,
`test_controllers_layers.py`.

---

## The lab app

| Screen / control | What it does | Inside |
|---|---|---|
| Log in | server and access key (Enter connects); a wrong key is refused right away | `WineApp.connect` -> `AppController.connect` -> `model_info` |
| **Grade a wine** tab | the 12 boxes with units, Grade this wine, Example: a red wine | `ClassifyView.grade` -> `AppController.parse` -> `grade` -> `GradingService.grade` |
| the answer | the grade in its colour, how sure, how many of the 5 neighbours agree, and the table of this wine next to them | `ClassifyView.show` |
| a bad box | the answer is cleared and the status bar names the box | `AppController.parse`, `check_wine` |
| **The model** tab | the version, the settings, the nested CV results, the learned weight of every feature | `ModelView.show`, `refresh` |
| **History** tab | my last gradings (loads when you open it) | `HistoryView.refresh` -> `history` |
| **Add a wine** tab | the form, the tasting score, Send for approval | `AddWineView.send` -> `add_wine` |
| the status bar | connected, the model, every message | `WineApp.status` |
| after a quiet half minute | the server closed the quiet connection; the next click opens a new one by itself | `GradeClient.send` |

Tests: `test_controllers_layers.py` (the controller with a fake client, the layer rules),
`test_server.py`.

---

## The databases

| File | Table | One row per | Written by |
|---|---|---|---|
| `winegrader_training.db` | `wines` | wine: 12 values, quality, grade, source, approved, flagged, `dup_of` | `import_data.py`, `approve_wines.py` |
| | `folds` | wine: its outer fold | `evaluate.py` |
| | `evaluations` | model and fold: settings, accuracy, macro-F1, recall of high | `evaluate.py`, `train.py` |
| | `learned_weights` | feature of an evaluation (and round) | the same |
| | `confusion` | cell of a confusion matrix | the same |
| | `predictions` | wine of a test fold: the predicted grade | `evaluate.py` |
| `winegrader_server.db` | `api_keys` | key: name, sha256, role | `add_key.py` |
| | `gradings` | graded wine: values, grade, how sure, version | `grade` |
| | `pending_wines` | wine from the lab waiting for the admin | `add_wine`; `pending` empties it |

Look inside with "DB Browser for SQLite", or:

```bash
python -c "import sqlite3; print(sqlite3.connect('winegrader_training.db').execute('select run, round(avg(macro_f1), 3) from evaluations group by run').fetchall())"
```
