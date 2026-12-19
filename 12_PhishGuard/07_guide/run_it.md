# Run the whole project on one computer - step by step

Everything here was run on a clean copy of [`solution/`](../solution); the outputs are real.
Your own project (from `starter/`) runs the same way once its stages are done. One computer is
enough: "machine A" (training) and "machine B" (server) are programs in separate terminals, each
with its own database file.

## 0. Once: Python and the packages

Already made the `.venv` in the repo root ([`00_common/`](../../00_common/README.md))? Then just
activate it and go to the project folder - it has everything; skip `python -m venv`.

Python 3.10 or newer. In a terminal, in the project folder (`solution/` or your copy of
`starter/`):

```bash
python -m venv .venv
.venv\Scripts\activate              # Windows   (Linux/macOS: source .venv/bin/activate)
pip install -r requirements.txt     # numpy, pandas, scikit-learn (the forest), matplotlib, pytest
python -m pytest -q                 # 60 passed (your starter: red until you fill the stages)
```

The URLs are already in `data/phishing_urls.csv`. Every new terminal: go to the project folder
and activate `.venv` again.

## 1. Once: the certificate and the keys (machine B)

```bash
python make_cert.py
python add_key.py liraz             # a client key
python add_key.py boss admin        # the admin key: deploy
```

```
wrote .../cert.pem and .../key.pem
client key for liraz: CXqGnvHwIhul8JjG6...
write it down now - it cannot be shown again
admin key for boss: i6TTTQd6rQ-uFZ_L-...
write it down now - it cannot be shown again
```

Copy each key now: the server keeps only its sha256. A second key for the same name:
`liraz already has a key - choose another name`. `cert.pem` is public; `key.pem` is the
server's secret - never copy it, never put it in git. "openssl not found" on Windows: add
`C:\Program Files\Git\usr\bin` to PATH, or use Git Bash.

## 2. Train (machine A)

```bash
python tune.py               # optional, about 45 seconds: the grid with 5-fold CV by domain
python train.py              # about 4 seconds
```

`tune.py` ends with:

```
best logistic_regression: {'lr': 0.1, 'reg': 0.001}  F1 0.752 ± 0.042
best random_forest: {'n_trees': 100, 'max_depth': None}  F1 0.845 ± 0.034
copy the best values into config.py
```

`train.py`:

```
urls 11429  train/val/test [8399, 1506, 1524]  domains shared by train and test: 0
logistic: 16 epochs, best F1 at epoch 6, last lr 0.05
logistic_regression  threshold 0.67   validation: precision 0.901  recall 0.596  F1 0.718  AUC 0.887
random_forest        threshold 0.69   validation: precision 0.902  recall 0.710  F1 0.794  AUC 0.915
saved .../bundle pg-20261219-172834
```

## 3. The test part - ONCE, at the end (stage 8)

```bash
python evaluate.py
```

```
test part: 1524 urls from domains never seen in training

logistic_regression  (threshold 0.67)  TP 430 FP 53 FN 329 TN 712
  precision  0.890   target >= 0.9   MISSED
  recall     0.567   target >= 0.55   OK
  auc        0.855   target >= 0.85   OK
random_forest  (threshold 0.69)  TP 523 FP 44 FN 236 TN 721
  precision  0.922   target >= 0.9   OK
  recall     0.689   target >= 0.7   MISSED
  auc        0.919   target >= 0.92   MISSED

accuracy at 0.5: ours 0.780   scikit-learn 0.777   gap 0.003   target < 0.01   OK
```

Three numbers are just under their targets - write them honestly in the book;
[`01_theory/06_threshold_metrics.md`](../01_theory/06_threshold_metrics.md) explains why (new
domains, a threshold chosen on validation). Never tune again after you have seen the test part.

## 4. Start the server (machine B) - terminal 1

```bash
python run_server.py
```

```
loaded model pg-20261219-172834
listening on 127.0.0.1:5070 (TLS)
```

The server reads `bundle/` when it starts. On one computer it shares that folder with
`train.py`, so a restarted server loads the newest training; a running server gets a new one
only by a deploy (step 5). Before any training: `no model loaded: model.json is missing - send
one with deploy.py`. Without a certificate: `no certificate - run make_cert.py first`.

## 5. Deploy (machine A -> B) - terminal 2

```bash
python deploy.py             # asks for the admin key
```

```
the server now uses pg-20261219-172834
```

A wrong key: `deploy failed: bad_key: unknown access key`; a client key:
`deploy failed: bad_key: deploy needs the admin key`. Before training:
`no bundle to send: model.json is missing - run train.py first`.

## 6. The app - terminal 2 (or 3)

```bash
python run_app.py
```

Paste the client key -> **Connect**: "connected (TLS) · model pg-... · threshold 0.67" (or
"no model on the server yet - deploy one").

- **Scan**: `http://secure-paypal.com.account-verify.info/login.php?user=me` -> **SUSPICIOUS**,
  risk 100%, real site: secure-paypal.com.account-verify.info. Why: "the address contains a lure
  word (login, verify...)" +6.74, "a famous brand name is in the address but it is not the site"
  +1.96, "the site ends with an unusual ending" +1.31.
  `https://www.wikipedia.org/wiki/Python` -> **looks legitimate**, risk 22%.
  `not a url at all` -> `bad_url: this is not a web address: the site name has a space`; an
  address over 2,048 characters -> `bad_url: the address is longer than 2048 characters`.
- **The verdict is correct / wrong** -> "Saved: the verdict was correct. Thank you." (you can
  change it; the last press counts).
- **History**: every scan, suspicious in red. **Export CSV...** warns that addresses can hold
  private data, then "3 scans written" (a folder that cannot be written: "cannot write the
  file: ..."). **Delete history** asks first, then empties it - for everyone, the server keeps one
  shared history.
- **Statistics**: the model and its validation results, scans per day, and the features behind
  the verdicts marked wrong.

## 7. Stop

Close the window; Ctrl+C in the server's terminal. On Windows, if Ctrl+C does nothing (the server
is waiting for a client), close that terminal window - or press Ctrl+Break.

## A 5-minute demo for the examiner

1. `python train.py`: the split by domain (0 shared domains), the callbacks, both thresholds.
2. `python run_server.py`, then `python run_app.py` with a client key.
3. A phishing address and a real one, the 3 reasons, the real site; a broken address.
4. The verdict buttons, History, Export, Statistics.
5. `python evaluate.py` output from the book: the test part once, honestly.

## When something goes wrong

| You see | Why | Do |
|---|---|---|
| `no certificate - run make_cert.py first` | no `cert.pem` yet | step 1 |
| `openssl not found` | Windows without Git's tools on PATH | add `C:\Program Files\Git\usr\bin` to PATH, or use Git Bash |
| `offline: no server` | the server is not running (or another program uses port 5070) | step 4 |
| `[Errno 98] Address already in use` / `[WinError 10048]` | a server is already running | stop the old one, or change `PORT` in `config.py` |
| `... CERTIFICATE_VERIFY_FAILED ...` | the app's `cert.pem` is not the server's | use the same `cert.pem` as the running server; restart the server after `make_cert.py` |
| `bad_key: unknown access key` | a typo in the key, or a key from another database | paste it again, or make a new one with `add_key.py` |
| `bad_key: deploy needs the admin key` | deploy with a client key | use the admin key |
| `bad_key: deploy is accepted only from the training station` | a deploy from an address that is not in `DEPLOY_FROM` (two computers) | add the training computer's IP to `DEPLOY_FROM` in the server's `config.py` |
| `no_model: no model is loaded` | nothing trained or deployed yet | steps 2 and 5 |
| `BundleError: model.json is missing` from `evaluate.py` | `evaluate.py` before `train.py` | step 2 |
| `running scripts is disabled on this system` (Windows, at `activate`) | PowerShell blocks scripts | run once `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`, or use a Command Prompt terminal |
| `python` opens the Microsoft Store (Windows) | Python is not on PATH | reinstall Python with "Add Python to PATH", or type `py` instead of `python` |
| Ctrl+C does not stop the server (Windows) | it is waiting for a client | close that terminal window, or press Ctrl+Break |
| `ModuleNotFoundError: No module named 'pandas'` | `.venv` is not active | activate it (step 0) |
| `NotImplementedError: stage 3` | a function of your starter is still empty | do that stage |
