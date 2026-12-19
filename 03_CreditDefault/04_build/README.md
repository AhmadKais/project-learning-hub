# Build your project - 7 stages

These are the 7 stages of the work plan in your proposal (about 16 weeks). Stage 6 (server, login,
hash) is split into 6a (the bundle, the scoring service, the database and the login) and 6b (the TLS
server and the client). Each page says what to read, what to write, how to check it, and what goes
into the book.

| Stage | Time (proposal) | What | Result to show |
|---|---|---|---|
| [1](stage_1.md) | 2 weeks | read and check the customers, undocumented codes, the analysis | the analysis report |
| [2](stage_2.md) | 2 weeks | signed log, one-hot, trend features, scaling, the split | the features table |
| [3](stage_3.md) | 3 weeks | logistic regression from scratch, AUC, the training loop | gradient check < 1e-5 |
| [4](stage_4.md) | 2 weeks | precision, recall, ROC, the threshold by cost, callbacks, tuning | the results table |
| [5](stage_5.md) | 2 weeks | the small network, class weights, fairness, the reasons | the comparison |
| [6a](stage_6a.md) | 1 week | the bundle with sha256, the scoring service, the database, the login | a changed bundle is refused |
| [6b](stage_6b.md) | 2 weeks | the TLS server and the client | the server and the client work |
| [7](stage_7.md) | 2 weeks | the training station, the agent's app, the book | submission |

## Getting started (once)

1. Copy the `starter/` folder to your own place (or your own git repo) and open it in VS Code.
2. Create the environment:

```bash
python -m venv .venv
.venv\Scripts\activate          # Windows  (Linux/macOS: source .venv/bin/activate)
pip install -r requirements.txt
python -m pytest -q             # almost everything is red - that is normal
```

The data (`data/credit_default.csv`, 30,000 customers, UCI, CC BY 4.0) is already in the folder.

3. Every empty function says `raise NotImplementedError("stage N")`. Do them stage by stage.
4. Stuck? [`06_solve/`](../06_solve/README.md) has every function: the problem, the test and the
   solution (hidden until you click).

## Rules for the whole project

- The scaling (mean, std) is fitted on the **training** customers only.
- Every setting - lr, λ, hidden size, early stopping **and the threshold** - is chosen on the
  validation customers. The test customers are opened **once**.
- `ml/` never imports tkinter, socket or sqlite3; the windows never open sockets, SQL or `ml/`.
- The bundle is JSON with sha256 - never pickle. The threshold is inside it.
- The server stores only C-numbers, never names. Passwords only as bcrypt hashes. All SQL uses `?`
  parameters. All settings in `config.py`.
- Every file at most 120 lines (a test checks it).
- Commit to git at the end of every working day.
