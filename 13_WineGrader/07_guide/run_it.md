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
pip install -r requirements.txt     # numpy, matplotlib, pytest, scikit-learn (one check only)
python -m pytest -q                 # 80 passed (your starter: red until you fill the stages)
```

The wines are already in `data/`. Every new terminal: go to the project folder and activate
`.venv` again.

## 1. The data (machine A, once)

```bash
python import_data.py
python analyse.py            # -> reports/analysis.md + 3 pictures
```

```
6497 wines imported, 0 rows refused
1177 exact copies marked (dup_of) - they never enter a split
72 values further than 5 std from the mean - kept, but look at them:
   wine 11: sulphates = 1.56
   ...
```

```
5320 wines (copies removed): 1359 red, 3961 white.

| grade | wines | share | red | white |
| low | 1988 | 37.4% | 640 | 1348 |
| medium | 2323 | 43.7% | 535 | 1788 |
| high | 1009 | 19.0% | 184 | 825 |
```

A second `import_data.py`: `the database already has 6497 wines - delete
winegrader_training.db to import again`. Before importing, `train.py` and `evaluate.py` say
`no wines - run import_data.py first`.

## 2. The honest measurement (machine A, stages 4-6)

```bash
python evaluate.py           # about 3 minutes -> reports/evaluation.md
```

```
fold 0: k-NN 0.562, network 0.545  (25 s)
fold 1: k-NN 0.578, network 0.600  (57 s)
fold 2: k-NN 0.604, network 0.544  (89 s)
fold 3: k-NN 0.569, network 0.577  (112 s)
fold 4: k-NN 0.599, network 0.583  (150 s)
k-NN macro-F1 0.582 ± 0.017; wrote reports/evaluation.md (2.5 min)
```

`reports/evaluation.md` has every model on the same folds (majority 0.203, centroid 0.491,
k-NN unscaled 0.487, k-NN 0.583, k-NN with learned weights 0.582, softmax 0.538, network
0.570), what every fold chose, the confusion matrix, red against white, and whether the k-d tree
pays. Open it in VS Code (Ctrl+Shift+V). Run it before `train.py`: the bundle carries these
results to the lab's model screen.

## 3. Train (machine A)

```bash
python train.py              # about 40 seconds
```

```
tuning: 134 settings -> zscore, p = 1, alpha = 0.5, k = 17 (inner macro-F1 0.590, recall of high 0.618)
  round 0: macro-F1 0.5884
  round 1: macro-F1 0.5966
  round 2: macro-F1 0.5966
weights: chlorides 2, density 0
wrote .../bundles/current (5320 wines, 40 s) - now: python deploy.py
```

## 4. Once: the certificate and the keys (machine B)

```bash
python make_cert.py
python add_key.py lab1               # a lab key
python add_key.py boss admin         # the admin key: deploy and the waiting wines
```

```
wrote .../cert.pem and .../key.pem
lab key for lab1: YAXeLUVB6SY_aXUoV...
write it down now - it cannot be shown again
admin key for boss: trhRCmguO2oojFyKc...
write it down now - it cannot be shown again
```

Copy each key now: the server keeps only its sha256. A new key for the same name replaces the
old one. `cert.pem` is public; `key.pem` is the server's secret - never copy it, never put it in
git. "openssl not found" on Windows: add `C:\Program Files\Git\usr\bin` to PATH, or use Git
Bash.

## 5. Start the server (machine B) - terminal 1

```bash
python run_server.py
```

```
WineGrader server on 127.0.0.1:5090, TLS, model: none - deploy one
```

Without a certificate: `no certificate - run make_cert.py first`.

## 6. Deploy (machine A -> B) - terminal 2

```bash
python deploy.py             # asks for the admin key
```

```
the server now runs model wg-1.0-20261219-174130
```

A wrong key: `deploy failed: unknown access key`; a lab key: `deploy failed: this needs the
admin key`.

## 7. The lab - terminal 2 (or 3)

```bash
python run_client.py
```

Paste the lab key -> **Connect** -> "connected - model wg-1.0-...". (Before a deploy: `no model
on the server - deploy one`.)

- **Grade a wine** (the example red wine is already filled) -> **Grade this wine** -> "LOW (100%
  sure)", "5 of the 5 most similar wines are low", and a table of this wine next to its 5
  neighbours (distances 0.0, 0.532, 1.006 ...). "9,4" in a box is read as 9.4. A letter in a
  box: `volatile_acidity: 'abc' is not a number`; a value out of range: `volatile_acidity must
  be between 0 and 2`.
- **The model**: "k = 17, p = 1, alpha = 0.5, zscore", "nested CV macro-F1 0.582, recall of high
  wines 0.579" and the learned weights (chlorides 2, density 0).
- **History**: my last gradings.
- **Add a wine**: the form and the tasting score -> **Send for approval** -> "sent, waiting for
  approval (#1) - most similar wines have another grade, the admin will check it" (that example
  was sent with score 9). A score like "nine": `quality must be a whole number 0..10`.

## 8. Approve the new wines (machine A, the admin)

```bash
python approve_wines.py fetch        # asks for the admin key
python approve_wines.py list
python approve_wines.py approve 6498
```

```
1 wines fetched, waiting for approval
#6498: alcohol 9.4, volatile acidity 0.7, red 1, quality 9  <- most similar wines disagree, check it
approved: 6498
```

A lab key for `fetch`: `this needs the admin key`; an id that is not waiting: `#5 is not waiting
- see: python approve_wines.py list`. Approved wines enter the next `train.py`; then deploy again.

## 9. Stop

Close the window; Ctrl+C in the server's terminal. On Windows, if Ctrl+C does nothing (the server
is waiting for a client), close that terminal window - or press Ctrl+Break.

## A 5-minute demo for the examiner

1. `reports/analysis.md` (the copies, the grades) and `reports/evaluation.md` (nested CV, the
   baselines, not nested vs nested).
2. `python run_server.py`, `python deploy.py`.
3. `python run_client.py`: grade the example, the 5 neighbours, a bad box; the model screen.
4. Add a wine that its neighbours disagree with, then `approve_wines.py fetch / list / approve`.

## When something goes wrong

| You see | Why | Do |
|---|---|---|
| `no wines - run import_data.py first` | the training database is empty | step 1 |
| `no bundle to send - run train.py first` | `deploy.py` before `train.py` | step 3 |
| `no certificate - run make_cert.py first` | no `cert.pem` yet | step 4 |
| `openssl not found` | Windows without Git's tools on PATH | add `C:\Program Files\Git\usr\bin` to PATH, or use Git Bash |
| `cannot reach the server: ...` | the server is not running (or another program uses port 5090) | step 5 |
| `[Errno 98] Address already in use` / `[WinError 10048]` | a server is already running | stop the old one, or change `PORT` in `config.py` |
| `... CERTIFICATE_VERIFY_FAILED ...` | the client's `cert.pem` is not the server's | use the same `cert.pem` as the running server; restart the server after `make_cert.py` |
| `unknown access key` | a typo, a replaced key, or a key from another database | paste it again, or make a new one |
| `this needs the admin key` | deploy or fetch with a lab key | use the admin key |
| `deploy only from the training station` | a deploy from a computer not in `DEPLOY_FROM` (two computers) | add its IP to `DEPLOY_FROM` in the server's `config.py` |
| `no model on the server - deploy one` | nothing deployed | step 6 |
| `running scripts is disabled on this system` (Windows, at `activate`) | PowerShell blocks scripts | run once `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`, or use a Command Prompt terminal |
| `python` opens the Microsoft Store (Windows) | Python is not on PATH | reinstall Python with "Add Python to PATH", or type `py` instead of `python` |
| Ctrl+C does not stop the server (Windows) | it is waiting for a client | close that terminal window, or press Ctrl+Break |
| `ModuleNotFoundError: No module named 'numpy'` | `.venv` is not active | activate it (step 0) |
| `NotImplementedError: stage 3` | a function of your starter is still empty | do that stage |
