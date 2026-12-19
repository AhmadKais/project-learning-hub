# Build your project - 8 stages

These are the 8 stages of the work plan in your proposal (stage 7 is split into 7a and 7b).
Each stage page says what to read first, which functions to write, how to check them, and
what goes into your project book.

| Stage | Time (proposal) | What | Result to show |
|---|---|---|---|
| [1](stage_1.md) | 2 weeks | the messages, duplicates, stratified split | overlap = 0 |
| [2](stage_2.md) | 2 weeks | the parser and the tokenizer, the 7 hand features | parser tests green |
| [3](stage_3.md) | 2 weeks | TF-IDF with pairs + hand features | the vector, features.json |
| [4](stage_4.md) | 3 weeks | Naive Bayes from scratch | the same as sklearn within 1e-9 |
| [5](stage_5.md) | 2 weeks | logistic regression, callbacks, metrics | gradient check passes |
| [6](stage_6.md) | 1 week | the threshold, 5-fold CV, the bundle | threshold.json, a bad bundle is refused |
| [7a](stage_7a.md) | 1 week | the database and the presenter | repository and presenter tests green |
| [7b](stage_7b.md) | 2 weeks | the TLS server, the app talking to it | the app works through the server |
| [8](stage_8.md) | 2 weeks | the final test, the book and the defence | submission |

## Getting started (once)

1. Copy the `starter/` folder to your own place (or your own git repo) and open it in VS Code.
2. Create the environment:

```bash
python -m venv .venv
.venv\Scripts\activate          # Windows  (Linux/macOS: source .venv/bin/activate)
pip install -r requirements.txt
python -m pytest -q             # almost everything is red - that is normal
```

The data (`data/SMSSpamCollection`, 5,574 SMS, 0.5 MB) is already in the folder.

3. Every empty function says `raise NotImplementedError("stage N")`. Do them stage by stage.
4. Stuck? [`06_solve/`](../06_solve/README.md) has every function: the problem, the test and the
   solution (hidden until you click).

## Rules for the whole project

- `model/` never imports tkinter, socket, sqlite3, sklearn or pickle (`tests/test_layers.py`).
- `view/` has no SQL and no model maths - it only calls the presenter.
- Everything that is learned is learned on the train part only. The test part is used once,
  in stage 8 (`evaluate.py`).
- All SQL uses `?` parameters. All settings are in `config.yaml`.
- Commit to git at the end of every working day.
