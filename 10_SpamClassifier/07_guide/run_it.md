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
pip install -r requirements.txt     # numpy, scipy, pandas, matplotlib, pyyaml, pytest, scikit-learn (one test only)
python -m pytest -q                 # 57 passed (your starter: red until you fill the stages)
```

The messages are already in `data/SMSSpamCollection`. Every new terminal: go to the project
folder and activate `.venv` again.

## 1. Train (machine A)

```bash
python tune.py               # optional, about 1.5 minutes: every setting with 5-fold CV
python train.py              # about 8 seconds
```

`tune.py` ends with:

```
best:
naive_bayes  {'alpha': 0.1}                   vocab   2000  F1 0.936 ± 0.012
logreg       {'lr': 2.0, 'lam': 1e-05}        vocab   2000  F1 0.939 ± 0.011
copy the best values into config.yaml
```

`train.py`:

```
train / validation / test: [3619, 776, 776]  feedback used: 0
validation naive_bayes  precision 0.989  recall 0.908  F1 0.947  AUC 0.992
validation logreg       precision 1.000  recall 0.888  F1 0.941  AUC 0.996
5-fold CV  naive_bayes  precision 0.979±0.016  recall 0.897±0.028  f1 0.936±0.012  auc 0.988±0.002
5-fold CV  logreg       precision 0.984±0.004  recall 0.897±0.023  f1 0.939±0.011  auc 0.994±0.004
logreg epochs: 64
threshold (naive_bayes): 0.56  - highest recall subject to precision >= 0.98
saved .../bundle version 2026-12-19-171953
```

## 2. The test part - ONCE, at the end (stage 8)

```bash
python evaluate.py
```

```
test part: 776 messages, 98 spam   (bundle 2026-12-19-171953)

naive_bayes  (threshold 0.56)   AUC 0.997
  confusion [[TN, FP], [FN, TP]] = [[676, 2], [5, 93]]
  precision          0.979   target >= 0.98   MISSED
  recall             0.949   target >= 0.85   OK
  f1                 0.964   target >= 0.9   OK
  fp_per_1000_ham    2.950   target <= 20   OK

logreg  (threshold 0.5)   AUC 0.996
  confusion [[TN, FP], [FN, TP]] = [[677, 1], [6, 92]]
  precision          0.989   target >= 0.98   OK
  ...
```

0.979 is 2 false alarms instead of 1 - say it honestly in the book; defence question 23 has the
answer. Never tune again after you have seen the test part.

## 3. Once: the certificate and the keys (machine B)

```bash
python server/make_cert.py
python add_key.py dana              # a client key
python add_key.py boss admin        # the admin key: Retrain and deploy
```

```
wrote .../server/cert.pem and .../server/key.pem
client key for dana: qKjjEW-wRbXrr1Ukz...
write it down now - it cannot be shown again
admin key for boss: 9DVivVxlJWvWF_Trz...
write it down now - it cannot be shown again
```

Copy each key now: the server keeps only its sha256. A second key for the same name:
`dana already has a key - choose another name`. `server/cert.pem` is public; `server/key.pem`
is the server's secret - never copy it, never put it in git. "openssl not found" on Windows: add
`C:\Program Files\Git\usr\bin` to PATH, or use Git Bash.

## 4. Start the server (machine B) - terminal 1

```bash
python run_server.py
```

```
loaded bundle 2026-12-19-171953
listening on 127.0.0.1:5060 (TLS)
```

The server reads `bundle/` when it starts. On one computer it shares that folder with
`train.py`, so a restarted server loads the newest training; a running server gets a new one only
by a deploy (step 5 or the Retrain tab). Without a bundle it says `no bundle loaded: missing
files: ... - send one with deploy.py`. Without a certificate:
`no certificate - run: python server/make_cert.py`.

## 5. Deploy (machine A -> B) - terminal 2

After training again, send the new bundle to the running server:

```bash
python deploy.py             # asks for the admin key
```

```
the server now uses version 2026-12-19-171953
```

A wrong key: `deploy failed: bad_key: unknown access key`; a client key:
`deploy failed: bad_key: admin key needed`.

## 6. The app - terminal 2 (or 3)

```bash
python run_app.py
```

Paste the client key -> **Connect**: "connected (TLS) · bundle ... · model naive_bayes ·
threshold 0.56".

- **Check a message**: "WINNER!! You have won a FREE prize. Call 09061701461 now to claim, only
  150p/min" -> **SPAM**, P(spam) 1.00, 2.5 ms; the words that decided: trigger_word_count +3.26,
  moneytoken_min +1.70, phonetoken_claim +1.62. "Hi Dana, are we still meeting for lunch
  tomorrow at 12?" -> **legitimate** because of lunch, meeting, let.
- **The verdict is wrong** -> "Thank you - saved as spam. It will be used next training." A
  second press: "check a message first - each verdict can be marked once".
- **History**: every check, newest first; the box above it shows only spam or only ham.
- **Retrain** (connect with the **admin** key): **Retrain with feedback** -> the curve grows ->
  "new version ...: 3620 training messages, 1 from feedback", both F1 next to the model now on
  the server -> **Deploy to the server** -> "The server now uses version ...". With a client key:
  `bad_key: admin key needed`.
- **Compare models**: **Show comparison** -> mean ± std on 5 folds, the precision-recall and ROC
  curves, the confusion matrix.

## 7. Stop

Close the window; Ctrl+C in the server's terminal. On Windows, if Ctrl+C does nothing (the server
is waiting for a client), close that terminal window - or press Ctrl+Break.

## A 5-minute demo for the examiner

1. `python train.py`: the split, both models, the threshold rule.
2. `python run_server.py`, then `python run_app.py` with a client key.
3. A spam and a real message, the five words, "the verdict is wrong", the history filter.
4. Connect with the admin key: Retrain with the feedback, the live curve, Deploy.
5. Compare models; `python evaluate.py` output from the book (the test part, once).

## When something goes wrong

| You see | Why | Do |
|---|---|---|
| `no certificate - run: python server/make_cert.py` | no `server/cert.pem` yet | step 3 |
| `openssl not found` | Windows without Git's tools on PATH | add `C:\Program Files\Git\usr\bin` to PATH, or use Git Bash |
| `offline: cannot reach the server` | the server is not running (or another program uses port 5060) | step 4 |
| `[Errno 98] Address already in use` / `[WinError 10048]` | a server is already running | stop the old one, or change `port` in `config.yaml` |
| `... CERTIFICATE_VERIFY_FAILED ...` | the app's `cert.pem` is not the server's | use the same `server/cert.pem` as the running server; restart the server after `make_cert.py` |
| `bad_key: unknown access key` | a typo in the key, or a key from another database | paste it again, or make a new one with `add_key.py` |
| `bad_key: admin key needed` | Retrain or deploy with a client key | connect with the admin key |
| `no_model: no bundle is loaded` | nothing trained or deployed yet | steps 1 and 5 |
| `no bundle to send: ... - run train.py first` | `deploy.py` before training | step 1 |
| `running scripts is disabled on this system` (Windows, at `activate`) | PowerShell blocks scripts | run once `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`, or use a Command Prompt terminal |
| `python` opens the Microsoft Store (Windows) | Python is not on PATH | reinstall Python with "Add Python to PATH", or type `py` instead of `python` |
| Ctrl+C does not stop the server (Windows) | it is waiting for a client | close that terminal window, or press Ctrl+Break |
| `ModuleNotFoundError: No module named 'yaml'` | `.venv` is not active | activate it (step 0) |
| `NotImplementedError: stage 3` | a function of your starter is still empty | do that stage |
