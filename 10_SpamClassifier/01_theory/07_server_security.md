# 07 · The server, the database and security

## Words you need

| Word | Meaning |
|---|---|
| TLS | encryption of the connection; the server proves who it is with a certificate |
| JSON line | one JSON object and "\n" - the end of the line is the end of the message |
| access key | a long random secret the app sends with every request; the admin key can also deploy. The server keeps only its sha256 |
| sha256 lookup | the server hashes the key it gets and asks SQLite for that hash - it never compares two keys with `==` |
| rate limit | at most 120 requests a minute from one connection |
| MVP | Model-View-Presenter: the view only shows, the presenter decides |

## The protocol

```
-> {"cmd": "classify", "key": "dana-key-123", "text": "WINNER!! Claim your prize..."}
<- {"status": "ok", "verdict": "spam", "probability": 0.9998, "threshold": 0.56,
    "model": "naive_bayes", "model_version": "2026-12-18-2110", "scan_id": 5,
    "top_reasons": [{"token": "claim", "weight": 2.17}, ...], "alert": false}
```

| cmd | key | what |
|---|---|---|
| classify | client | check a message, save the scan |
| feedback | client | "scan 5 is really ham" |
| history | client | the last scans, filter by verdict |
| model_info | client | version, threshold, CV results, alert |
| feedback_export | admin | the feedback not used yet (for retraining) |
| deploy | admin | a new bundle; checked before it replaces the old one |

Any error -> `{"status": "error", "error": "bad_key", ...}` and the server closes the
connection.

## The limits

| Attack | Defence |
|---|---|
| listening on the network | TLS (`ssl`, self-signed certificate made with openssl) |
| no key / a wrong key | `bad_key`: the sha256 of the key is looked up in `access_keys` |
| a stolen database | it has only sha256 values of random 32-character keys - they cannot be turned back into keys |
| a 2 GB line | `readline(1 MB + 1)` -> `too_large` |
| a 1 MB text | `max_text` 100,000 characters |
| 10,000 requests | 120 a minute per connection -> `rate_limit` |
| 1,000 connections | a semaphore of 20 -> `busy` |
| a client that never sends | 30 s timeout |
| a changed bundle | sha256 checksum over all the files -> `bad_bundle`, the old bundle stays |
| a pickle with code inside | the bundle is JSON only - nothing in it can run |
| SQL injection | `?` parameters only |

## Swapping the bundle safely

Many client threads use the model at the same time. `ModelHolder.swap()` builds the new
filter first and then replaces it under a lock, so a request sees the old bundle or the new
one - never half of each.

## The database

`scans` keeps only the first 500 characters (privacy). `feedback` points to a scan
(`FOREIGN KEY`, `PRAGMA foreign_keys = ON`). `training_runs`, `metrics` (mean, std) and
`vocabulary_stats` (the top 50 spam and ham words of every run) are on machine A.

## The alert

If the users marked more than 5% of last week's verdicts as wrong, `classify` and `model_info`
return `"alert": true` and the app says "time to retrain".

## MVP

The view (Tkinter) has no logic: it calls `presenter.on_check(text)` and the presenter calls
back `view.show_verdict(reply)`. So `test_presenter.py` tests all the logic with a fake view -
no window opens.

## All the patterns

| Pattern | Where | Why |
|---|---|---|
| Strategy | `Classifier` (ABC): `NBClassifier`, `LogRegClassifier` | the comparator, the threshold and the server use both the same way |
| Template Method | `Feature.value()` calls `compute()`: `CapsRatio`, `UrlCount`... | one place turns every feature into a float; each feature writes only its own rule |
| Observer | `Callback`: `LossLogger`, `Checkpoint`, `EarlyStopping`, `FunctionCallback` | the training loop calls them after every epoch and does not know them |
| Command | `server/protocol.py`: one method per cmd in a table | a new command is one new method; unknown commands are refused in one place |
| Repository | `ScanRepository`, `FeedbackRepository`, `RunRepository`, `KeyRepository` | all the SQL behind methods |
| MVP | `view/` / `presenter/` / `model/` (above) | the view only shows; the presenter is tested without a window |

`tests/test_layers.py` checks the layers: `model/` imports no tkinter, socket or sqlite3.

## Common mistakes

- Keeping the keys themselves in the code, the config or the database - keep only their sha256, and
  make them with `add_key.py`.
- Reading `recv(1024)` and hoping the whole JSON is there - read a line.
- `pickle.load` on a file that came over the network.
