# Every feature - what it does, how to use it, where it lives

For each feature: what the user does, what happens inside, the code, and the test that checks
it. Screenshots: [`06_solve/FINISHED.md`](../06_solve/FINISHED.md). How to start every program:
[`run_it.md`](run_it.md).

## The programs

| Program | Who uses it | Start it with |
|---|---|---|
| training station (machine A) | the data person | `python run_station.py` (or `python train.py`) |
| reports (machine A) | the data person, for the book | `analyse.py`, `evaluate.py`, `check_fairness.py`, `check_balance.py` |
| server (machine B) | nobody - it waits for clients | `python run_server.py` |
| monthly scoring (machine B) | the manager, once a month | `python score_month.py` |
| agent desk | the bank's agents | `python run_client.py` |

On one computer, run them in separate terminals.

---

## Training station

### Train tab

| Control | What it does | Inside | Code |
|---|---|---|---|
| trend features | adds 3 features made by hand: "late payments growing", "months late out of 6", "bill / limit" | `Preprocessor(trend=True)` | `ml/preprocess.py` |
| use sex, age, marriage | puts the sensitive fields in the model (off by default - the fairness check showed it is fairer without them) | `Preprocessor(sensitive=...)` | `ml/preprocess.py` |
| logistic lr, logistic lambda | the logistic regression's learning rate and L2 | `fit_logistic` | `ml/tuning.py` |
| hidden neurons, network lr | the network's size and learning rate | `fit_network` | `ml/tuning.py` |
| **Train both** | trains the logistic regression (full batch) and then the network (mini-batches of 64), both with early stopping; the loss and AUC of both grow live (train dotted, validation solid); the button is disabled meanwhile | `TrainController.start` -> `train_both`; `LiveChart` callback -> queue -> `TrainTab.poll` | `controllers/train_controller.py`, `ml/pipeline.py`, `views/train_tab.py` |
| the result | both validation AUCs, the main model (the network only if 0.01 better), the threshold, precision and recall | `train_both`, `ThresholdPicker.pick`, `report` | `ml/pipeline.py`, `ml/threshold.py` |
| bundle | written to `bundles/current` after each training: the preprocessor, both models, the threshold, the results, and `meta.json` with the sha256 | `save_bundle` | `ml/bundle.py` |
| **Deploy to machine B** | server, manager name, password -> sends the bundle; the status shows the version the server now runs | `TrainController.deploy` -> `CreditClient.deploy` | `controllers/` |

### ROC and threshold tab
After every training: the ROC curves of both models on the validation customers (how many
defaulters we find for how many payers we bother), and the cost of every threshold for the main
model - a call costs 10, a missed default 50 - with the chosen threshold dashed. Code:
`Station.show_roc`, `TrainController.chart_data`.

### Runs tab
Every training ever made, from `creditdefault_training.db`: the model, its settings, the
validation AUC, the threshold, the time. Every epoch of every run is saved too (table
`epochs`). Code: `Station.show_runs`, `RunRepository`.

Tests: `test_loader.py`, `test_preprocessor.py`, `test_logistic.py` (with the gradient check),
`test_threshold_callbacks.py`, `test_network_fairness.py`, `test_controllers_layers.py`.

## The reports (for the book)

| Script | What it finds | Output |
|---|---|---|
| `analyse.py` | 30,000 customers, 22.1% do not pay; the default rate by education, age, sex and this month's status (2 months late: 69% default); the signed log of the bills; the strongest fields | `reports/analysis.md`, `bill_log.png` |
| `evaluate.py` | the grid of settings, trend features or not, the learning curves, the threshold and how the prices move it, then the test customers **once**: logistic AUC 0.7531, network 0.7758, and scikit-learn's logistic for comparison | `reports/results.md`, `curves_*.png`, `cost.png`, `roc.png` |
| `check_fairness.py` | the errors by sex, age band and marriage, with and without the sensitive fields (FPR gap by sex 9.0% -> 2.4%) | `reports/fairness.md` |
| `check_balance.py` | class weights in the loss against only moving the threshold - the gain is too small, the threshold does the balancing | `reports/balance.md` |

---

## Command-line tools

| Command | What it does |
|---|---|
| `python train.py` | trains both models with `config.py`'s settings, writes the bundle and the runs |
| `python make_cert.py [ip]` | the server's certificate and key, once |
| `python add_user.py NAME agent\|manager` | a user; the password is typed twice, never on the command line |
| `python deploy.py MANAGER [ip]` | sends `bundles/current` to the running server |
| `python make_month_file.py` | writes `data/this_month.csv`: the test customers without the answer |
| `python score_month.py [file]` | scores a month file with the deployed model and fills the risk list |

---

## Server

One JSON line in, one JSON line out, over TLS. After `login` the client gets a **token**
(valid 60 minutes) and sends it with every message, so a new connection does not need the
password again.

| Request (`cmd`) | Who | What it does |
|---|---|---|
| `login` | anyone | bcrypt check, lock after 5 failed tries in 15 minutes; returns the token and the role |
| `score` | agent | checks all 23 fields (whole numbers in range), returns the risk, call or not, 3 reasons and the model version; with a customer number it is saved to the risk list |
| `risk_list` | agent | the top 10% by risk, riskiest first, with who called them |
| `contacted` | agent | marks "I called" - only the first agent succeeds, so nobody calls twice |
| `export` | agent | the risk list rows; the export is written in the server's log (who, how many) |
| `model` | agent | the version, the main model, the threshold and the results |
| `deploy` | manager | checks a new bundle in a new folder (sha256, every key) and swaps it under a lock; a broken bundle is refused and the old model stays |

Errors are `{"ok": false, "error": CODE, "message": TEXT}` (and `field` for a bad field):

| Code | When |
|---|---|
| `bad_request` | not JSON, an unknown command |
| `unauthorized` | not logged in, an old token, a wrong password, locked, deploy without a manager |
| `invalid_field` | a field missing, not a whole number, out of range, a bad customer number, a broken bundle |
| `no_model` | nothing deployed yet |
| `too_large` | a line over 8 KB (a manager's deploy may be 2 MB) |
| `slow_down` | more than 20 messages in one second |
| `busy` | 20 clients are already connected |

Security, layer by layer: TLS (the client checks the certificate); bcrypt with a lock and a
dummy check for unknown names; tokens that expire; a role per command; every field checked;
customer numbers only (`C` + digits - never a name or an ID card); SQL only with `?`; 8 KB
lines, 20 messages a second, 10 s timeout, 20 clients; deploy checked before it replaces
anything; every export logged. Code: `server/`. Tests: `test_repositories_auth.py`,
`test_bundle_scorer.py`, `test_server.py` (with a quiet connection, a 9 KB line, a bad field).

---

## Agent desk

| Screen / control | What it does | Inside |
|---|---|---|
| Log in | server, user name, password (Enter logs in); wrong -> the reason in the status bar | `DeskApp.connect` -> `DeskController.login` |
| **Risk list** tab | the top 10% with risk, three reasons, who called and when | `RiskTab.refresh` -> `cmd: risk_list` |
| Refresh | loads the list again (another agent may have called someone) | the same |
| I called this customer | marks the chosen row; "already called by someone else" if another agent was first | `RiskTab.mark` -> `cmd: contacted` -> `ScoreRepository.mark_contacted` |
| Export to CSV | writes the list to a file on this computer; the server logs who exported | `RiskTab.export` -> `DeskController.export` |
| **Score a customer** tab | 5 personal boxes and 6 months of late status, bill and payment | `CustomerTab` |
| Example | fills a customer 2 months late with a growing bill | `CustomerTab.example` |
| Score | the risk (red = call, green = no call), the decision and the three reasons; a bad box turns red with the reason | `DeskController.to_customer` -> `cmd: score` -> `ScoringService.score` |
| the status bar | who is logged in, the model and its threshold, and every message | `DeskApp.status` |
| after 60 minutes | the login is old; the window goes back to the login form | `DeskController.message`, `DeskApp.status` |
| after a quiet minute | the server closed the quiet connection; the next click opens a new one by itself (the token goes with it) | `CreditClient.send` |

Tests: `test_controllers_layers.py` (the desk controller with a fake client, the windows never
import `socket`, `sqlite3` or `ml`), `test_server.py` (the whole flow end to end).

---

## The databases

| File | Table | One row per | Written by |
|---|---|---|---|
| `creditdefault_training.db` | `runs` | training: model, settings, validation AUC, threshold | the station, `train.py` |
| | `epochs` | epoch of a run | the same |
| `creditdefault_server.db` | `scores` | customer: risk, call, reasons, model, who called and when | `score_month.py`, `score` with a customer number, `contacted` |
| | `users` | user: name, bcrypt hash, role | `add_user.py` |
| | `login_attempts` | login try: name, ok or not, time | `login` |
| | `exports` | export: who, how many rows, when | `export` |

Look inside with "DB Browser for SQLite", or:

```bash
python -c "import sqlite3; print(sqlite3.connect('creditdefault_server.db').execute('select username, rows, at from exports').fetchall())"
```
