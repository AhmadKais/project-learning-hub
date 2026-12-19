# Build your project - 8 stages

These are the 8 stages of the work plan in your proposal. Two changes: stages 1 and 2 are in
the other order (the split by domain needs the parser, so the parser comes first), and stage 7
is split into 7a and 7b. Each page says what to read, what to write, how to check it, and what
goes into the book.

| Stage | Time (proposal) | What | Result to show |
|---|---|---|---|
| [1](stage_1.md) | 2 weeks | the URL parser (RFC 3986) and its trick cases | parser tests green, same host as urllib |
| [2](stage_2.md) | 2 weeks | the data, cleaning, split by domain | 0 shared domains |
| [3](stage_3.md) | 2 weeks | the 18 features, histograms, the scaler | feature table, histograms |
| [4](stage_4.md) | 3 weeks | logistic regression from scratch | gradient check, gap to sklearn < 0.01 |
| [5](stage_5.md) | 2 weeks | callbacks, monitoring, 5-fold tuning, the forest | the tuning table |
| [6](stage_6.md) | 2 weeks | threshold, explanation, model bundle | PR curve, a bad bundle refused |
| [7a](stage_7a.md) | 1 week | the database | repository tests green |
| [7b](stage_7b.md) | 2 weeks | the TLS server, the client, the three screens | the app works through the server |
| [8](stage_8.md) | 2 weeks | the final test, security checks, the book | submission |

## Getting started (once)

1. Copy the `starter/` folder to your own place (or your own git repo) and open it in VS Code.
2. Create the environment:

```bash
python -m venv .venv
.venv\Scripts\activate          # Windows  (Linux/macOS: source .venv/bin/activate)
pip install -r requirements.txt
python -m pytest -q             # almost everything is red - that is normal
```

The data (`data/phishing_urls.csv`, 11,430 URLs, 0.8 MB, CC BY 4.0) is already in the folder.

3. Every empty function says `raise NotImplementedError("stage N")`. Do them stage by stage.
4. Stuck? [`06_solve/`](../06_solve/README.md) has every function: the problem, the test and the
   solution (hidden until you click).

## Rules for the whole project

- The program **never visits** a scanned URL (`tests/test_security.py` checks it).
- `phishguard/ml` and `phishguard/data` never import tkinter; `socket` only in the server and
  the client.
- Everything learned (scaler, weights, threshold) comes from train / validation only. The test
  part is opened once, in stage 8 (`evaluate.py`).
- All SQL uses `?` parameters. All settings are in `config.py`.
- Commit to git at the end of every working day.
