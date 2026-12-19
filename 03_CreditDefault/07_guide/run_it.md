# Run the whole project on one computer - step by step

Everything here was run on a clean copy of [`solution/`](../solution); the outputs are real.
Your own project (from `starter/`) runs the same way once its stages are done. One computer is
enough: "machine A" (training) and "machine B" (server) are two programs in two terminals, each
with its own database file.

## 0. Once: Python and the packages

Already made the `.venv` in the repo root ([`00_common/`](../../00_common/README.md))? Then just
activate it and go to the project folder - it has everything; skip `python -m venv`.

Python 3.10 or newer. In a terminal, in the project folder (`solution/` or your copy of
`starter/`):

```bash
python -m venv .venv
.venv\Scripts\activate              # Windows   (Linux/macOS: source .venv/bin/activate)
pip install -r requirements.txt     # numpy, matplotlib, bcrypt, pytest, scikit-learn (only to compare)
python -m pytest -q                 # 55 passed (your starter: red until you fill the stages)
```

The customers file is already in `data/credit_default.csv`. Every new terminal: go to the
project folder and activate `.venv` again.

## 1. The reports (machine A, stages 1-5)

```bash
python analyse.py            # a few seconds -> reports/analysis.md
python evaluate.py           # about 3 minutes -> reports/results.md + pictures
python check_fairness.py     # -> reports/fairness.md
python check_balance.py      # about 1 minute -> reports/balance.md
```

Open the `.md` files in VS Code (Ctrl+Shift+V shows them with the pictures). They are the
chapters of your book: the data, the experiments, fairness, class weights.

## 2. Once: the certificate and the users (machine B)

```bash
python make_cert.py
python add_user.py dana agent        # asks for the password twice (8+ characters, not shown)
python add_user.py boss manager
```

```
wrote .../cert.pem and .../key.pem
agent dana saved
manager boss saved
```

`cert.pem` is public (the clients check the server with it); `key.pem` is the server's secret -
never copy it, never put it in git. "openssl not found" on Windows: add
`C:\Program Files\Git\usr\bin` to PATH, or run the command in Git Bash. A short password, or two
different typings, gives `too short, or the two do not match` and nothing is saved.

## 3. Train (machine A)

```bash
python train.py              # about 20 seconds
```

```
validation AUC: logistic 0.7685, network 0.7872
main model: network, threshold 0.33 -> precision 55.2%, recall 58.9% on the validation customers
bundle written to .../bundles/current
```

Or with the window: `python run_station.py` -> **Train both** (the curves of both models grow
live) -> the **ROC and threshold** and **Runs** tabs. Every control is explained in
[`features.md`](features.md).

## 4. Start the server (machine B) - terminal 1

```bash
python run_server.py
```

```
CreditDefault server on 127.0.0.1:5100, TLS, model: none - deploy one
```

Leave it open - it runs until Ctrl+C.

## 5. Deploy the model (machine A -> B) - terminal 2

```bash
python deploy.py boss        # asks for boss's password
```

```
the server now runs model cd-1.0-20261219-165426
```

(The version ends with the training's date and time.) An agent cannot deploy:
`python deploy.py dana` -> `deploy failed: a manager account is needed to deploy`. The station
window has the same thing in its **Deploy to machine B** box.

## 6. This month's risk list (machine B)

```bash
python make_month_file.py    # the 4,500 test customers without the answer = "this month"
python score_month.py
```

```
wrote 4500 customers to .../data/this_month.csv
scored 4500 customers (0 bad rows skipped); 1061 above the threshold 0.33; the risk list shows the top 10%
```

Before a deploy, `score_month.py` says `no model on this server: ... - deploy one first`.

## 7. The agent - terminal 2 (or 3)

```bash
python run_client.py
```

Log in as `dana` (the server box already says 127.0.0.1). A wrong password shows
`Please log in: wrong name or password`; 5 wrong tries lock the user for 15 minutes.

- **Risk list**: "450 of 4500 customers, the riskiest first". The first is about 93%: "late in
  6 of the last 6 months", "8 months late now", "late payments are growing". Choose a row ->
  **I called this customer** -> "C... marked as called", and your name appears in the row. A
  second agent who tries the same customer gets "was already called by someone else".
  **Export to CSV** saves the 450 rows; the server writes the export in its log.
- **Score a customer**: **Example** fills a customer 2 months late with a growing bill ->
  **Score** -> "risk 53%", "call this customer", and the three reasons. Age 150 -> the age box
  turns red and the status says `Check the field: AGE = 150 is outside 18..100`. Type a
  customer number (like C00042) and the score is also saved to the risk list.

## 8. Stop

Close the windows; Ctrl+C in the server's terminal. On Windows, if Ctrl+C does nothing (the server
is waiting for a client), close that terminal window - or press Ctrl+Break.

## A 5-minute demo for the examiner

1. `reports/analysis.md` (22% do not pay - why accuracy means little) and `reports/results.md`
   (the targets: logistic AUC 0.7531 ≥ 0.74, network 0.7758 ≥ 0.76).
2. `python run_station.py`: Train both (the live curves), the ROC and the cost curve, the runs.
3. `python run_server.py`, Deploy from the station, `python score_month.py`.
4. `python run_client.py`: a wrong password, the risk list, "I called", export, a customer by
   hand, a bad field painted red.
5. `reports/fairness.md`: the errors by sex with and without the sensitive fields.

## When something goes wrong

| You see | Why | Do |
|---|---|---|
| `no certificate - run make_cert.py first` | no `cert.pem` yet | step 2 |
| `openssl not found` | Windows without Git's tools on PATH | add `C:\Program Files\Git\usr\bin` to PATH, or use Git Bash |
| `The system is not available now: cannot reach the server ...` | the server is not running (or another program uses port 5100) | step 4 |
| `[Errno 98] Address already in use` / `[WinError 10048]` | a server is already running | stop the old one (Ctrl+C), or change `PORT` in `config.py` |
| `... CERTIFICATE_VERIFY_FAILED ...` | the client's `cert.pem` is not the server's (you made a new one, or another server answers on that port) | use the same `cert.pem` as the running server; restart the server after `make_cert.py` |
| `The system is not ready yet: no model on the server yet` | nothing deployed | step 5 |
| the risk list is empty ("0 of 0") | the month was not scored | step 6 |
| `deploy failed: a manager account is needed to deploy` | an agent tried to deploy | use a manager account |
| `Please log in: too many failed tries - wait 15 minutes` | 5 wrong passwords | wait 15 minutes |
| the login form comes back with `Please log in: log in again` | the login is valid for 60 minutes | log in again |
| `running scripts is disabled on this system` (Windows, at `activate`) | PowerShell blocks scripts | run once `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`, or use a Command Prompt terminal |
| `python` opens the Microsoft Store (Windows) | Python is not on PATH | reinstall Python with "Add Python to PATH", or type `py` instead of `python` |
| Ctrl+C does not stop the server (Windows) | it is waiting for a client | close that terminal window, or press Ctrl+Break |
| `ModuleNotFoundError: No module named 'numpy'` | `.venv` is not active | activate it (step 0) |
| `NotImplementedError: stage 3` | a function of your starter is still empty | do that stage |
