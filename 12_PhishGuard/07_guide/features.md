# Every feature - what it does, how to use it, where it lives

For each feature: what the user does, what happens inside, the code, and the test that checks
it. Screenshots: [`06_solve/FINISHED.md`](../06_solve/FINISHED.md). How to start every program:
[`run_it.md`](run_it.md).

## The programs

| Program | Who uses it | Start it with |
|---|---|---|
| training (machine A) | the data person | `python train.py`, `python tune.py`, `python evaluate.py` |
| server (machine B) | nobody - it waits for clients | `python run_server.py` |
| the app | anyone with a key | `python run_app.py` |

On one computer, run them in separate terminals.

---

## Training (machine A)

| Step | What happens | Code | Test |
|---|---|---|---|
| parse | the address split like a browser does, with no regex: the real host is after the last `@`, `%40` is decoded first; an empty, too long, host-less or spaced address is refused | `ml/parser.py` | `test_parser.py` (against `urlsplit`) |
| data | 11,430 URLs -> 11,429; split 70 / 15 / 15 by **domain** (6,502 domains), so no site is in two parts | `ml/dataset.py` | `test_dataset.py` |
| features | 18 numbers per address: length, subdomains, IP host, `@`, https, port, Punycode, dots, hyphens, digits, lure words, a brand that is not the site, a rare ending, entropy, the longest word, vowels | `ml/features.py`, `ml/features_text.py`, `ml/extractor.py` | `test_features.py` |
| scale | (x - mean) / std with the training part's numbers | `ml/scaler.py` | `test_features.py` |
| logistic regression | from scratch, mini-batches, L2; Checkpoint (best F1), EarlyStopping (10), ReduceLR (halve after 5) | `ml/logistic.py`, `ml/callbacks.py`, `ml/trainer.py` | `test_logistic.py` (gradient check), `test_callbacks.py` |
| random forest | scikit-learn, for the comparison only | `ml/forest.py` | - |
| threshold | the lowest threshold whose validation precision is ≥ 0.90 | `ml/evaluator.py` | `test_threshold.py` |
| tune | 12 + 9 settings, 5-fold CV grouped by domain | `ml/tuning.py`, `tune.py` | `test_tuning.py` |
| bundle | 4 JSON files, a sha256, the code version | `ml/bundle.py` | `test_bundle.py` |
| the final test | once, at the end: both models against the targets, and ours against scikit-learn's | `evaluate.py` | - |

---

## Command-line tools

| Command | What it does |
|---|---|
| `python make_cert.py [ip]` | the server's certificate and key, once |
| `python add_key.py NAME [client\|admin]` | a new key, printed once; only its sha256 is stored |
| `python deploy.py [ip]` | sends `bundle/` to the running server with the admin key |

---

## Server

One JSON line in, one JSON line out, over TLS. Every message carries the access key.

| Request (`cmd`) | Key | What it does |
|---|---|---|
| `scan` | client | the verdict, the risk, the threshold, the version, the real host, the 3 reasons and a sentence, the time; saved with all 18 values |
| `history` | client | the last scans (at most 1,000) with the user's feedback |
| `feedback` | client | "the verdict was correct / wrong" for one scan (the last answer counts) |
| `stats` | client | scans and suspicious per day, the 5 features behind the wrong verdicts, the model |
| `delete_history` | client | deletes every scan and its feature rows (one shared history) |
| `deploy` | admin, from `DEPLOY_FROM` only | checks the bundle (every file, the sha256, the code version), saves it and swaps it under a lock; a bad bundle is refused and the old model stays |

Errors are `{"status": "error", "error": CODE, "message": TEXT}`, and then the server closes the
connection (the app opens a new one by itself):

| Code | When |
|---|---|
| `bad_json` | the line is not JSON |
| `bad_request` | no `cmd`, a wrong scan id or feedback |
| `unknown_cmd` | a command that does not exist |
| `bad_key` | an unknown key, a client key for deploy, a deploy from another computer |
| `bad_url` | an empty, too long, host-less or spaced address |
| `no_model` | no model loaded yet |
| `bad_bundle` | a deploy with a missing file, a wrong sha256 or another code version |
| `too_large` | a request over 64 KB |
| `busy` | 20 clients are already connected |

Security, layer by layer: the server **never opens the scanned address** (a test checks no file
uses `urlopen` or `requests`); TLS (the app checks the certificate); keys stored only as sha256;
a role per command and deploy only from the training station; the parser without regex and one
simple pattern for words (no ReDoS); SQL only with `?`; 64 KB requests, 2,048-character
addresses, 30 s timeout, 20 clients; JSON bundles with a hash, never pickle; the export warns
about private data. Code: `server/`. Tests: `test_security.py`, `test_server.py`,
`test_repositories.py`.

---

## The app

| Screen / control | What it does | Inside |
|---|---|---|
| access key + **Connect** | keeps the key, shows the model and the threshold (or "no model on the server yet"), loads the statistics | `AppController.connect` -> `stats` |
| **Scan** tab: the address + Scan (or Enter) | the verdict, the risk bar, the numbers, the **real site** as plain text (never a link), the 3 reasons with their weight, the sentence | `AppController.scan` -> `scan` -> `Predictor.scan` |
| The verdict is correct / wrong | saves the user's answer for the last scan | `AppController.feedback` -> `feedback` |
| **History** tab: Refresh | every scan, suspicious in red | `AppController.load_history` -> `history` |
| Export CSV... | warns about private data, then writes the rows to a file | `HistoryView.export`, `AppController.export_csv` |
| Delete history | asks, then deletes every scan on the server | `AppController.delete_history` -> `delete_history` |
| **Statistics** tab: Refresh | the model and its validation numbers, 14 days of scans, the features behind the wrong verdicts | `AppController.load_stats` -> `stats` |
| the status bar | connected, the model, every message | `App.show_message` |
| errors | a message box with the reason; the app keeps running | `AppController.call`, `App.show_error` |
| after a quiet half minute | the server closed the quiet connection; the next click opens a new one by itself | `ScanClient.send` |

Tests: `test_controller.py` (the controller with a fake window and client), `test_security.py`.

---

## The databases

| File | Table | One row per | Written by |
|---|---|---|---|
| `phishguard_server.db` | `scans` | scanned address: host, verdict, risk, reasons, time, feedback | `scan`; `feedback` fills the answer |
| | `features_log` | feature of a scan: raw value and contribution | `scan` |
| | `access_keys` | key: name, sha256, role | `add_key.py` |
| `phishguard_training.db` | `training_runs` | model trained: settings, threshold, validation F1, test results | `train.py`; `evaluate.py` adds the test |
| | `run_metrics` | epoch of a run, with the learning rate | `train.py` |
| | `dataset_urls` | URL: its domain, label and part | `train.py` |

Look inside with "DB Browser for SQLite", or:

```bash
python -c "import sqlite3; print(sqlite3.connect('phishguard_training.db').execute('select model_type, threshold, test_precision, test_recall from training_runs').fetchall())"
```
