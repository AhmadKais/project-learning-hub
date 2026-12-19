# Run the whole project on one computer - step by step

Everything here was run on a clean copy of [`solution/`](../solution); the outputs are real.
Your own project (from `starter/`) runs the same way once its stages are done. One computer is
enough: "machine A" (training) and "machine B" (server) are just two programs in two terminals.

## 0. Once: Python and the packages

Already made the `.venv` in the repo root ([`00_common/`](../../00_common/README.md))? Then just
activate it and go to the project folder - it has everything; skip `python -m venv`.

You need Python 3.10 or newer. In a terminal, in the project folder (`solution/` or your copy of
`starter/`):

```bash
python -m venv .venv
.venv\Scripts\activate              # Windows   (Linux/macOS: source .venv/bin/activate)
pip install -r requirements.txt     # numpy, pandas, matplotlib, bcrypt, pytest
python download_data.py             # once: the 119,390 bookings (17 MB) -> data/hotel_bookings.csv
python -m pytest -q                 # 50 passed (your starter: red until you fill the stages)
```

Every new terminal: go to the project folder and activate `.venv` again.

## 1. Once: the certificate and the users

```bash
python server/make_cert.py
```

```
wrote .../server/cert.pem and .../server/key.pem
```

`cert.pem` is public (the client uses it to check the server). `key.pem` is the server's secret:
never copy it, never put it in git. "openssl not found" on Windows: add
`C:\Program Files\Git\usr\bin` to PATH, or run the command in Git Bash.

```bash
python add_user.py dana reception     # asks for the password (8+ characters, not shown)
python add_user.py boss admin
```

```
added dana as reception
added boss as admin
```

A short password gives `at least 8 characters` and nothing is saved.

## 2. Train a model (machine A)

From the command line:

```bash
python train.py logistic
```

```
epoch  1  train ...
...
sizes train/val/test: [78703, 12828, 27859]
nobody cancels: acc 0.588
simple rule:    acc 0.595  f1 0.585
logistic: acc 0.763  auc 0.862  f1 0.661
threshold by cost: 0.96  acc 0.689
City Hotel   auc 0.872  cancel rate 0.439
Resort Hotel auc 0.850  cancel rate 0.351
saved .../bundles/v1
```

`python train.py mlp` trains the network (AUC 0.872, threshold 0.86) and saves `bundles/v2`.
`python train.py compare` shows why the split is by time (random 0.898 AUC, time 0.863).

Or with the window: `python run_trainer.py` -> choose the model -> **Train** (the curves grow
epoch by epoch) -> **Export bundle** (saved in the next `bundles/vN`). Every button is explained
in [`features.md`](features.md).

## 3. Start the server (machine B) - terminal 1

```bash
python run_server.py bundles/v1
```

```
{'ok': True, 'version': 'bundles/v1'}
listening on 127.0.0.1:5050 (TLS)
```

Leave this terminal open: the server runs until Ctrl+C. Without a bundle
(`python run_server.py`) it runs too, but every booking gets `no_model`.

## 4. The reception - terminal 2

```bash
python run_client.py
```

Log in as `dana`. A wrong password shows `unauthorized: wrong name or password, or locked`
(5 wrong tries lock the user for 15 minutes).

- **Booking** tab: the form starts with a normal booking. Press **Compute risk**. With the
  `bundles/v1` model the default booking gets **0.83** with the reasons "+ travel agent number
  9", "+ guest from PRT", "+ no special requests" - below the threshold (0.96), so no advice.
  Change the deposit to *Non Refund* and the lead time to 200: **1.00**, red, with
  "send a reminder or ask for a deposit". A lead time of 900 gives `invalid_field: lead_time`.
- **Arrival day** tab: `2017-07-15` -> **Show**: "2 bookings, about 1.8 expected to cancel",
  riskiest first. **Export CSV** saves the table:

```
ref,arrival,nights,segment,deposit,cancel_prob
B-1002,2017-07-15,3,Online TA,Non Refund,0.999
B-1001,2017-07-15,3,Online TA,No Deposit,0.835
```

## 5. A new model without stopping the server - terminal 3

```bash
python train.py mlp          # saves bundles/v2
python deploy.py v2          # asks for an admin name and password
```

```
admin name: boss
password:
the server now uses .../bundles/v2
```

`dana` gets `refused: unauthorized: admin only`. `python deploy.py ../v1` gets
`refused: invalid_field: folder is a bundle name inside bundles/, like v2`.

## 6. Stop

Close the windows; press Ctrl+C in the server's terminal. On Windows, if Ctrl+C does nothing (the server
is waiting for a client), close that terminal window - or press Ctrl+Break.

## A 5-minute demo for the examiner

1. `python run_trainer.py`: **Leak check** (reservation_status = 1.000 - the leak), **Random vs
   time split** (the random split is too optimistic), **Train** an mlp (the live curves, early
   stopping), **Export bundle**.
2. `python run_server.py bundles/vN` in a second terminal.
3. `python run_client.py`: a wrong password, then a good one; a normal booking and a risky one
   (the reasons); a bad field; the arrival day and its export.
4. The security checks in [`04_build/stage_6b.md`](../04_build/stage_6b.md).

## When something goes wrong

| You see | Why | Do |
|---|---|---|
| `no certificate - run: python server/make_cert.py` | no `server/cert.pem` yet | step 1 |
| `openssl not found` | Windows without Git's tools on PATH | add `C:\Program Files\Git\usr\bin` to PATH, or use Git Bash |
| `[Errno 111] Connection refused` / `[WinError 10061]` in the window | the server is not running | step 3 in another terminal |
| `[Errno 98] Address already in use` / `[WinError 10048]` | a server is already running on port 5050 | stop the old one (Ctrl+C), or change `PORT` in `config.py` |
| `no_model: no model is deployed` | the server started without a bundle | `python run_server.py bundles/v1`, or `deploy.py` |
| `bad_request: bundle files are missing` | that `bundles/vN` folder is not complete | train and export again |
| `bad_request: sha256 does not match, the bundle was changed` | a file of the bundle was changed after saving | train and export again |
| `unauthorized: ... locked` | 5 wrong passwords | wait 15 minutes |
| `FileNotFoundError: ... hotel_bookings.csv` | the data was not downloaded | `python download_data.py` |
| `running scripts is disabled on this system` (Windows, at `activate`) | PowerShell blocks scripts | run once `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`, or use a Command Prompt terminal |
| `python` opens the Microsoft Store (Windows) | Python is not on PATH | reinstall Python with "Add Python to PATH", or type `py` instead of `python` |
| Ctrl+C does not stop the server (Windows) | it is waiting for a client | close that terminal window, or press Ctrl+Break |
| `ModuleNotFoundError: No module named 'numpy'` | `.venv` is not active | activate it (step 0) |
| `NotImplementedError: stage 3` | a function of your starter is still empty | do that stage |
