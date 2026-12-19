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
pip install -r requirements.txt     # numpy, matplotlib, pytest
python -m pytest -q                 # 60 passed (your starter: red until you fill the stages)
```

The matches are already in `data/results.csv` (50,093 matches, 1872 to November 2026). Every
new terminal: go to the project folder and activate `.venv` again.

## 1. The reports (machine A, stages 1-5)

```bash
python analyse.py            # 2 seconds -> reports/analysis.md
python evaluate.py           # about 1.5 minutes -> reports/results.md + pictures
```

```
- 50,093 matches 1872-11-30 .. 2026-11-17, 0 bad rows
- 335 teams after merging old names (3 renames)
- used by the model (from 1995): 29,986; train 19,334, validation 3,935, test 6,717
...
Chosen: K = 40, H = 100, same K, lr = 1.0
...
| frequencies | 1.0511 | 1.0507 | 0.6337 | 47.7% |
| elo + fixed draw | 0.9148 | 0.8939 | 0.5248 | 60.4% |
| elo + softmax | 0.8905 | 0.8726 | 0.5131 | 60.4% |

Targets: log loss <= 0.90 -> 0.8726; accuracy >= 57% -> 60.4%
...
## World Cup 2022 with the ratings from the day before it (10,000 runs, 2.5 s)
Argentina won it. Our chance for Argentina: 24.0%
One prediction: 0.026 ms (target < 10 ms).
```

Open the `.md` files in VS Code (Ctrl+Shift+V shows them with the pictures). They are the
chapters of your book.

## 2. Once: the certificate and the users (machine B)

```bash
python make_cert.py
python add_user.py dana              # a journalist; asks for the password twice (8+ characters, not shown)
python add_user.py boss admin
```

```
wrote .../cert.pem and .../key.pem
journalist dana saved
admin boss saved
```

`cert.pem` is public (the clients check the server with it); `key.pem` is the server's secret -
never copy it, never put it in git. "openssl not found" on Windows: add
`C:\Program Files\Git\usr\bin` to PATH, or run the command in Git Bash. A short password, or two
different typings, gives `too short, or the two do not match` and nothing is saved.

## 3. Train (machine A)

```bash
python train.py              # 3 seconds; or: python train.py 60 50  (K and H)
```

```
validation log loss 0.8905, best epoch 124
top 10: Spain 2166, Argentina 2111, England 2081, France 2057, Portugal 2016, Brazil 1987, Colombia 1973, ...
bundle written to .../bundles/current
```

Or with the window: `python run_station.py` -> **Train** (the loss curves grow live) ->
**Ratings over time** -> **Runs**. Every control is explained in [`features.md`](features.md).

## 4. Start the server (machine B) - terminal 1

```bash
python run_server.py
```

```
MatchPredict server on 127.0.0.1:5095, TLS, model: none - deploy one
```

Leave it open - it runs until Ctrl+C.

## 5. Deploy the model (machine A -> B) - terminal 2

```bash
python deploy.py boss        # asks for boss's password
```

```
the server now runs model mp-1.0-20261219-171057
```

(The version ends with the training's date and time.) A journalist cannot deploy:
`python deploy.py dana` -> `deploy failed: an admin account is needed to deploy`. The station
window has the same thing in its **Deploy to machine B** box.

## 6. The journalist - terminal 2 (or 3)

```bash
python run_client.py
```

Log in as `dana` (the server box already says 127.0.0.1). A wrong password shows
`Please log in: wrong name or password`; 5 wrong tries lock the user for 15 minutes.

- **Predict a match**: Israel at home against Norway -> "Israel 1699 - Norway 1905 (Elo
  ratings)" and three bars: Israel wins 25%, draw 27%, Norway wins 48%. A team that is not in the
  list -> `Check the fields: choose both teams from the list`.
- **Tournament**: **World Cup 2022 groups** -> **Simulate** -> "10000 tournaments in 2.28 s -
  with today's ratings": Spain 27.3%, Argentina 19.1%, England 15.4%, France 10.3% ... A group of
  3 teams -> `Check the fields: every group is 4 team names`.
- **Ratings**: all 335 teams, Spain first with 2166.
- **My predictions**: every prediction you made, with the result once it is known.

## 7. A new result (the admin) - any terminal

```bash
python add_result.py boss Israel Norway 2 1      # add "neutral" at the end for a neutral ground
```

```
new ratings: {'Israel': 1725, 'Norway': 1879}
```

The server's ratings learn at once - predict Israel against Norway again and the chances moved.
The new ratings are written into the server's bundle, so stopping and starting the server keeps
them. A new deploy brings the trained ratings back, so add the match to `data/results.csv` too
before the next training. Wrong input:

```
failed: unknown team: Narnia
the goals must be whole numbers, like 2 1
failed: goals must be 0..50
failed: admins only                  (a journalist tried)
```

## 8. Stop

Close the windows; Ctrl+C in the server's terminal. On Windows, if Ctrl+C does nothing (the server
is waiting for a client), close that terminal window - or press Ctrl+Break.

## A 5-minute demo for the examiner

1. `reports/analysis.md` (home advantage, the years split by time) and `reports/results.md`
   (the grid, the two baselines, test log loss 0.8726 ≤ 0.90, calibration).
2. `python run_station.py`: Train (the live curves), ratings over time, the runs.
3. `python run_server.py`, Deploy from the station.
4. `python run_client.py`: a wrong password, Israel - Norway, the World Cup 2022, ratings,
   history.
5. `python add_result.py ...` and predict the same match again.

## When something goes wrong

| You see | Why | Do |
|---|---|---|
| `no certificate - run make_cert.py first` | no `cert.pem` yet | step 2 |
| `openssl not found` | Windows without Git's tools on PATH | add `C:\Program Files\Git\usr\bin` to PATH, or use Git Bash |
| `The system is not available now: cannot reach the server ...` | the server is not running (or another program uses port 5095) | step 4 |
| `[Errno 98] Address already in use` / `[WinError 10048]` | a server is already running | stop the old one (Ctrl+C), or change `PORT` in `config.py` |
| `... CERTIFICATE_VERIFY_FAILED ...` | the client's `cert.pem` is not the server's | use the same `cert.pem` as the running server; restart the server after `make_cert.py` |
| `The system is not ready yet: no model on the server yet` | nothing deployed | step 5 |
| `deploy failed: an admin account is needed to deploy` | a journalist tried to deploy | use an admin account |
| `Please log in: too many failed tries - wait 15 minutes` | 5 wrong passwords | wait 15 minutes |
| the login form comes back with `Please log in: log in again` | the login is valid for 60 minutes | log in again |
| the station's chart says `no ratings for: ...` | not trained yet, or a typo in a name | Train first; the names are as in the Ratings tab |
| `running scripts is disabled on this system` (Windows, at `activate`) | PowerShell blocks scripts | run once `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`, or use a Command Prompt terminal |
| `python` opens the Microsoft Store (Windows) | Python is not on PATH | reinstall Python with "Add Python to PATH", or type `py` instead of `python` |
| Ctrl+C does not stop the server (Windows) | it is waiting for a client | close that terminal window, or press Ctrl+Break |
| `ModuleNotFoundError: No module named 'numpy'` | `.venv` is not active | activate it (step 0) |
| `NotImplementedError: stage 3` | a function of your starter is still empty | do that stage |
