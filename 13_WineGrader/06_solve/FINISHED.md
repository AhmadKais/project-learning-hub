# The finished project

Everything below was run with the code in [`solution/`](../solution) on the UCI Wine Quality data
(Cortez et al., 2009, CC BY 4.0). The full reports: [`analysis.md`](../solution/reports/analysis.md)
and [`evaluation.md`](../solution/reports/evaluation.md).

## Run it

```bash
cd solution
pip install -r requirements.txt
python -m pytest -q                       # 79 passed
python import_data.py                     # 6,497 wines, 1,177 copies marked
python analyse.py                         # the data chapter
python evaluate.py                        # nested CV of 7 models, about 3 minutes
python train.py                           # the final model, about 40 s
python make_cert.py                       # once (openssl)
python add_key.py seif lab                # prints a key once
python add_key.py admin admin
python run_server.py                      # machine B
python deploy.py                          # from machine A (asks for the admin key)
python run_client.py                      # the lab
```

## Results (nested cross-validation, 5 × 5 folds, 2.6 minutes)

| Target from the proposal | Result |
|---|---|
| macro-F1 ≥ 0.55 | **0.582 ± 0.017** |
| recall of high wines ≥ 0.55 | **0.579** |
| ≥ 10 points of accuracy over "always medium" | 0.589 against 0.437: **15 points** |
| ≥ 0.05 macro-F1 over the class centres | 0.582 against 0.491: **+0.09** |
| scaled clearly better than raw | 0.583 against 0.487 |
| learned against uniform weights | 0.582 against 0.583 - no gain; explained in [chapter 6](../01_theory/06_tuning_weights_callbacks.md) |
| k-NN = scikit-learn (uniform weights) | 100% the same predictions |
| k-d tree = linear search | 1,000 of 1,000 queries |
| tree measures < 25% of the wines with 4 features | 20.1% (12 features: 98.1%) |
| gradient check < 1e-6 | softmax and the network |
| < 20 ms per wine | 0.7 ms (k-NN); 1.4 ms for a full round trip over TLS |
| nested CV < 10 minutes | 2.6 minutes |

| Model, same folds | macro-F1 | accuracy | recall high |
|---|---|---|---|
| always medium | 0.203 | 0.437 | 0.00 |
| class centres | 0.491 | 0.495 | 0.68 |
| k-NN, raw values | 0.487 | 0.499 | 0.43 |
| k-NN, scaled | 0.583 | 0.590 | 0.58 |
| **k-NN, scaled + learned weights** | **0.582** | **0.589** | **0.58** |
| softmax | 0.538 | 0.543 | 0.68 |
| network | 0.570 | 0.573 | 0.70 |

Red wines 0.609 accuracy, white 0.582. The final model (all the wines): z-score, p = 1,
alpha = 0.5, k = 17, chlorides × 2, density × 0. The server uses the linear search: the k-d tree
is 12 times slower in 12 dimensions.

## The lab application

Grading a wine: the answer, how sure, and the 5 most similar wines feature by feature.

![grade high](screens/grade_high.png)

A wine that is in the database: its twin at distance 0 decides alone - 100% sure.

![grade low](screens/grade_low.png)

pH 15 is refused by the server, and the message names the value.

![refused](screens/grade_refused.png)

The model: the settings, the nested result and the learned weights.

![model](screens/model.png)

Adding a wine: it waits for the admin. This one says quality 8 while its 5 nearest wines are
low, so it is flagged.

![add wine](screens/add_wine_flagged.png)

![history](screens/history.png)

![login](screens/login.png)

## The files

| Folder | Files | What |
|---|---|---|
| `ml/` | loader, analysis, scaler, metrics, scores, classifier, index, kdtree, knn, baselines, folds, fold_distances, callbacks, weights, tuning, netfit, softmax, mlp, evaluation, prune, report, bundle, grading, errors | the learning layer - no GUI, no sockets, no SQL |
| `data_access/` | db, wine_repository, eval_repository, server_repository, schema.sql | all the SQL |
| `server/` | controller, grade_server, keys | the grading server on machine B |
| `controllers/` | grade_client, app_controller | between the windows and the server |
| `views/` | style (colours and fonts), widgets, app, classify_view, model_view, history_view, add_wine_view | Tkinter only |
| `tests/` | 15 test files | pytest |
| root | config, import_data, analyse, evaluate, train, add_key, make_cert, run_server, deploy, approve_wines, run_client | scripts |
