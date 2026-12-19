# 8 · Two machines, the bundle and security

## The picture

```
MACHINE A (training)                         MACHINE B (grading server)
import_data.py, evaluate.py, train.py         run_server.py   (TCP + TLS, a thread per client)
   -> bundles/current/                            loads bundles/server/
      train.json  scaler.json                     the lab application (run_client.py)
      model.json  meta.json        deploy ->      sends 12 raw values, gets the grade + 5 wines
```

## The bundle

| file | holds |
|---|---|
| train.json | the scaled training wines, their grades and wine ids |
| scaler.json | the scaling: the kind and the a / b of every feature |
| model.json | k, p, alpha, the weights **and the feature names in order** |
| meta.json | version, date, results, the sha256 of the other three |

**JSON, never pickle** - loading a pickle runs code that is inside it; a JSON file is only data.

**The sha256** of every file is checked before loading: changed weights → refused, the old
model stays.

## The most fragile part: the order of the features

The weights are 12 numbers. If machine B read the columns in another order, the weight of
alcohol would be applied to pH - the sizes still match, nothing crashes, and every answer is
wrong in silence. So `model.json` carries the names, and `Bundle.load` compares them **name by
name** with ours. A mismatch → refused.

## The protocol: one JSON line each way

```
{"cmd": "grade", "key": "...", "wine": [7.4, 0.70, 0.00, 1.9, 0.076, 11, 34, 0.9978, 3.51, 0.56, 9.4, 1]}
{"status": "ok", "grade": "low", "confidence": 1.0, "neighbours": [[1, "low", 0.0, [...]], ...]}
```

| command | who | |
|---|---|---|
| grade, history, add_wine, model_info | a lab key | |
| deploy, pending | the admin key | deploy only from the training station's address |

The client sends the **raw** lab values; the server scales them with the bundle's scaler - the
client never needs to know the model.

## Security

| threat | defence |
|---|---|
| a CSV with text, missing or impossible values | `read_csv` / `check_row`: every row checked, refused with the reason |
| a huge file | a size limit before reading |
| poisoning: a wine sent with a false score | it waits in `pending_wines`; `approve_wines.py` brings it to machine A; it trains only after approval; a wine whose 5 nearest mostly disagree is **flagged** |
| changed bundle | sha256 |
| feature order | names checked in order |
| pickle | JSON only |
| listening on the network | TLS; the client checks the server's certificate |
| unknown clients | access keys - only their sha256 is stored (a long random key needs no slow hash) |
| flooding | at most 20 clients, 20 requests per second per connection, a line limit, a timeout |
| SQL injection | `?` parameters everywhere |
| a bad request | 12 numbers, each in range, is_red 0 or 1 - checked on the server, not only in the window |

## Speed

k-NN prediction 0.7 ms; a full round trip over TLS (check, scale, predict, save to history)
**1.4 ms**. The target was under 20 ms.


## The layers and the patterns

```
views/        Tkinter only - never sockets or SQL
controllers/  AppController, GradeClient
server/       ServerController (the protocol), keys, GradeServer (TLS socket)
data_access/  Database and the repositories - the only place with SQL
ml/           loader, scalers, k-NN, the indexes, softmax, the network, GradingService, Bundle
```

| Pattern | Where | Why |
|---|---|---|
| Strategy | `Classifier` (ABC): `KNNClassifier`, `MajorityClassifier`, `CentroidClassifier`, `SoftmaxClassifier`, `NeuralNetClassifier` | nested cross-validation runs every model with the same code |
| Strategy | `NeighbourIndex`: `LinearIndex`, `KDTreeIndex` | k-NN does not know how its neighbours are found - so the two could be timed fairly |
| Observer | `Callback`: `HistoryLogger`, `Checkpoint`, `EarlyStopping` | the training loop calls them and does not know them |
| Facade | `GradingService`: check → scale → predict → explain | the server calls one method |
| Repository | `WineRepository`, `ServerRepository`, `EvaluationRepository` | all the SQL behind methods |
| MVC | views / controllers / ml + server | the windows never open a socket or a database |

`tests/test_controllers_layers.py` checks the layers (`test_layers`) and that every query uses `?`
parameters (`test_sql_uses_parameters`).

