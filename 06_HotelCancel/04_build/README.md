# Build your project - 7 stages

These are the 7 stages of the work plan in your proposal. Each stage page says what to read
first, which functions to write, how to check them, and what goes into your project book.

| Stage | Time (proposal) | What | Result to show |
|---|---|---|---|
| [1](stage_1.md) | 2 weeks | load the data, explore it, find the leak | leak report |
| [2](stage_2.md) | 2 weeks | split by time, the Encoder | feature table |
| [3](stage_3.md) | 3 weeks | logistic regression from scratch, tests | gradient check passes |
| [4](stage_4.md) | 2 weeks | the network, callbacks, tuning | results table |
| [5](stage_5.md) | 2 weeks | threshold by cost, the reasons, the whole run | analysis |
| [6a](stage_6a.md) | 1 week | checked bundle, database, passwords | bundle and login tests green |
| [6b](stage_6b.md) | 2 weeks | server, client, the screens on two machines | two machines working |
| [7](stage_7.md) | 2 weeks | the project book and the defence | submission |

## Getting started (once)

1. Copy the `starter/` folder to your own place (or your own git repo) and open it in VS Code.
2. Create the environment:

```bash
python -m venv .venv
.venv\Scripts\activate          # Windows  (Linux/macOS: source .venv/bin/activate)
pip install -r requirements.txt
python download_data.py         # the 119,390 bookings (17 MB)
python -m pytest -q             # almost everything is red - that is normal
```

3. Every empty function says `raise NotImplementedError("stage N")`. Do them stage by stage.
4. Stuck? [`06_solve/`](../06_solve/README.md) has every function: the problem, the test and the
   solution (hidden until you click).

## Rules for the whole project

- `ml/` never imports tkinter, socket or sqlite3 (`tests/test_layers.py` checks it).
- Everything that is learned is learned on the train part only.
- All SQL uses `?` parameters.
- Commit to git at the end of every working day.
