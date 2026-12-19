# Build your project - 7 stages

These are the 7 stages of the work plan in your proposal. Stage 6 (server, bundle, hash) is split
into 6a (the bundle, the database and the login) and 6b (the TLS server and the client). Each page
says what to read, what to write, how to check it, and what goes into the book.

| Stage | Time (proposal) | What | Result to show |
|---|---|---|---|
| [1](stage_1.md) | 2 weeks | read and check the matches, merge old names, kinds, continents, split by years | the data chapter |
| [2](stage_2.md) | 2 weeks | Elo, and its tests | the hand example = the code |
| [3](stage_3.md) | 2 weeks | softmax with gradient descent, early stopping | gradient check < 1e-6 |
| [4](stage_4.md) | 2 weeks | baselines, log loss, Brier, calibration, the K × H grid | log loss ≤ 0.90 on 2020+ |
| [5](stage_5.md) | 2 weeks | the tournament simulation | 10,000 World Cups < 10 s |
| [6a](stage_6a.md) | 1 week | the bundle with sha256, the predictor, the database, the login | a changed bundle is refused |
| [6b](stage_6b.md) | 2 weeks | the TLS server and the client | predictions through the server |
| [7](stage_7.md) | 3 weeks | the training station, the journalist's app, the book | submission |

## Getting started (once)

1. Copy the `starter/` folder to your own place (or your own git repo) and open it in VS Code.
2. Create the environment:

```bash
python -m venv .venv
.venv\Scripts\activate          # Windows  (Linux/macOS: source .venv/bin/activate)
pip install -r requirements.txt
python -m pytest -q             # almost everything is red - that is normal
```

The data (`data/results.csv`, 50,093 matches, CC0) is already in the folder.

3. Every empty function says `raise NotImplementedError("stage N")`. Do them stage by stage.
4. Stuck? [`06_solve/`](../06_solve/README.md) has every function: the problem, the test and the
   solution (hidden until you click).

## Rules for the whole project

- Elo sees the matches in **date order**, and the feature `d` is saved **before** the update.
- Split by **years**, never at random. K, H, the learning rate and the epochs are chosen on
  2016-2019. The test years (2020 on) are opened **once**.
- `ml/` never imports tkinter, socket or sqlite3; the windows never open sockets or SQL.
- The bundle is JSON with sha256 - never pickle.
- Passwords only as salted scrypt hashes. All SQL uses `?` parameters. All settings in `config.py`.
- Every file at most 120 lines (a test checks it).
- Commit to git at the end of every working day.
