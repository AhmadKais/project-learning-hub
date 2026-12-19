# Every feature - what it does, how to use it, where it lives

For each feature: what the user does, what happens inside, the code, and the test that checks
it. Screenshots: [`06_solve/FINISHED.md`](../06_solve/FINISHED.md). How to start every program:
[`run_it.md`](run_it.md).

## The programs

| Program | Who uses it | Start it with |
|---|---|---|
| training (machine A) | the data person | `python train.py`, `python tune.py`, `python evaluate.py` |
| server (machine B) | nobody - it waits for clients | `python run_server.py` |
| the app | anyone with a key; the admin also retrains | `python run_app.py` |

On one computer, run them in separate terminals.

---

## Training (machine A)

| Step | What happens | Code | Test |
|---|---|---|---|
| read the data | 5,574 SMS, exact duplicates removed (5,171 left), split 70 / 15 / 15 with the same share of spam; the test part stays locked | `model/data.py` | `test_data.py` |
| parse | e-mail headers split from the body; capitals, HTML tags and links counted **before** cleaning; links, money and phone numbers become the tokens `urltoken`, `moneytoken`, `phonetoken` | `model/email_parser.py` | `test_parser.py` |
| tokenize | lower case, "freeeee" -> "free", stop words and short words out, single words and word pairs | `model/tokenizer.py` | `test_tokenizer.py` |
| features | TF-IDF over the 2,000 most frequent tokens of the training part + 7 hand features scaled to 0..1 | `model/features.py`, `model/hand_features.py` | `test_features.py` |
| Naive Bayes | counts with smoothing (alpha 0.1), in log space | `model/naive_bayes.py` | `test_naive_bayes.py` (against scikit-learn) |
| logistic regression | mini-batch gradient descent with L2, early stopping and the best epoch kept | `model/logreg.py`, `model/callbacks.py` | `test_logreg.py` (gradient check) |
| threshold | the best recall with precision ≥ 0.98, on validation only | `model/threshold.py` | `test_threshold.py` |
| compare | 5-fold CV: mean ± std of precision, recall, F1, AUC | `model/comparator.py` | `test_comparator.py` |
| tune | 12 + 9 settings, each with 5-fold CV; on a tie the simpler model | `model/tuner.py`, `tune.py` | - |
| bundle | JSON files + one sha256 over all of them | `model/bundle.py` | `test_bundle.py` |
| the final test | once, at the end: both models against the 4 targets | `evaluate.py` | - |

`python train.py feedback.csv` adds extra labelled messages (columns `text` and `label`).

---

## Command-line tools

| Command | What it does |
|---|---|
| `python server/make_cert.py [ip]` | the server's certificate and key, once |
| `python add_key.py NAME [client\|admin]` | a new key, printed once; only its sha256 is stored |
| `python deploy.py [ip]` | sends `bundle/` to the running server with the admin key |

---

## Server

One JSON line in, one JSON line out, over TLS. Every message carries the access key.

| Request (`cmd`) | Key | What it does |
|---|---|---|
| `classify` | client | the verdict, P(spam), the threshold, the model, the 5 words that decided, a sentence, the time in ms; saved as a scan (500 characters at most); `alert` if over 5% of last week's scans were marked wrong |
| `feedback` | client | "this verdict was wrong": the scan id and the right label |
| `history` | client | the last scans (at most 500), optionally only spam or only ham |
| `model_info` | client | the version, the main model, the threshold, the CV results, the false positives, the alert |
| `feedback_export` | admin | the feedback not used for training yet, with the message text |
| `deploy` | admin | checks the bundle (every file, the checksum), saves it, swaps it under a lock, marks the feedback as used; a bad bundle is refused and the old one stays |

Errors are `{"status": "error", "error": CODE, "message": TEXT}`, and then the server closes the
connection (the app opens a new one by itself):

| Code | When |
|---|---|
| `bad_json` | the line is not JSON |
| `bad_request` | no `cmd`, no text, a wrong scan id or label |
| `unknown_cmd` | a command that does not exist |
| `bad_key` | an unknown key, or a client key for an admin command |
| `no_model` | no bundle loaded yet |
| `bad_bundle` | a deploy with a missing file or a wrong checksum |
| `too_large` | a request over 1 MB, or a text over 100,000 characters |
| `rate_limit` | more than 120 requests in a minute |
| `busy` | 20 clients are already connected |

Security, layer by layer: TLS (the app checks the certificate); keys stored only as sha256 and
never in the code or `config.yaml`; a role per command; every field checked; SQL only with `?`;
1 MB requests, 100,000-character texts, 120 a minute, 30 s timeout, 20 clients; JSON bundles
with a checksum, never pickle; only 500 characters of a message are kept. Code: `server/`.
Tests: `test_server.py`, `test_reconnect.py`, `test_repositories.py`.

---

## The app

| Screen / control | What it does | Inside |
|---|---|---|
| access key + **Connect** | keeps the key, shows the bundle, the model and the threshold, loads the history | `Presenter.on_connect` -> `model_info` |
| **Check a message** tab: Check | the verdict in big letters, the P(spam) bar, the details, the 5 words (+ spam, - legitimate), the sentence | `Presenter.on_check` -> `classify` -> `SpamFilter.check` |
| Load file... | reads a .txt or .eml file into the box | `CheckTab.load_file` |
| The verdict is wrong | sends the other label; once per verdict | `Presenter.on_feedback` -> `feedback` |
| History + all / spam / ham | the last 100 checks | `Presenter.on_history` -> `history` |
| an alert | "Many verdicts were marked wrong this week - time to retrain." | `classify` returns `alert` |
| **Retrain** tab: Retrain with feedback | admin key: gets the feedback, trains both models on this computer in a thread, the loss curve live, then both F1 next to the model now on the server | `Presenter.on_retrain`, `poll` |
| Deploy to the server | sends the new bundle and the feedback ids; the run is written to the training database | `Presenter.on_deploy` -> `deploy` |
| **Compare models** tab: Show comparison | mean ± std of 4 metrics on 5 folds, PR and ROC curves, the confusion matrix | `Presenter.on_compare`, `CompareTab.show` |
| the status bar | connected, the model, every message | `MainWindow.show_message` |
| errors | a message box with the reason; the app keeps running | `Presenter.call`, `MainWindow.show_error` |
| after a quiet half minute | the server closed the quiet connection; the next click opens a new one by itself | `ScanClient.send` |

Tests: `test_presenter.py` (the presenter with a fake window and client), `test_layers.py` (the
window never imports the model, SQL or sockets).

---

## The databases

| File | Table | One row per | Written by |
|---|---|---|---|
| `spam_server.db` | `scans` | checked message: 500 characters, verdict, probability, reasons, time | `classify` |
| | `feedback` | "the verdict was wrong": the right label, used or not | `feedback`; `deploy` marks it used |
| | `access_keys` | key: name, sha256, role | `add_key.py` |
| `spam_training.db` | `training_runs` | training: version, how many messages, how many from feedback, threshold | `train.py`, Deploy in the app |
| | `metrics` | CV metric of a run: mean and std | the same |
| | `vocabulary_stats` | one of the 50 strongest spam or ham words of a run | the same |

Look inside with "DB Browser for SQLite", or:

```bash
python -c "import sqlite3; print(sqlite3.connect('spam_server.db').execute('select verdict, count(*) from scans group by verdict').fetchall())"
```
