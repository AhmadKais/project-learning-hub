# Build your project - 8 stages

These are the 8 stages of the work plan in your proposal (with its stage 6b). Stage 7 is split
into 7a (the bundle and the database) and 7b (the server, the client and the windows). Each page
says what to read, what to write, how to check it, and what goes into the book.

| Stage | Time (proposal) | What | Result to show |
|---|---|---|---|
| [1](stage_1.md) | 2 weeks | read the files, check every row, find the copies, the wines table | 6,497 wines, 1,177 copies |
| [2](stage_2.md) | 2 weeks | data analysis: shares, histograms, correlations, far values | the data chapter with figures |
| [3](stage_3.md) | 2 weeks | the scalers, the distance, the linear search | raw against scaled |
| [4](stage_4.md) | 3 weeks | k-NN with the vote and alpha, baselines, scores, stratified folds | k-NN = scikit-learn; F1 against the baselines |
| [5](stage_5.md) | 2 weeks | the k-d tree | the same neighbours on 1,000 queries |
| [6](stage_6.md) | 3 weeks | tuning, callbacks, learned weights with the incremental trick | the tuning table, the weights |
| [6b](stage_6b.md) | 2 weeks | softmax and the network with backprop; nested CV for all models | gradient check; the nested table |
| [7a](stage_7a.md) | 1 week | the bundle, the grading service, the database | a changed bundle is refused |
| [7b](stage_7b.md) | 2 weeks | the TLS server, the client, the lab windows | the whole system working (one computer is enough) |
| [8](stage_8.md) | 2 weeks | evaluate.py, the k-d tree measurement, the book | submission |

## Getting started (once)

1. Copy the `starter/` folder to your own place (or your own git repo) and open it in VS Code.
2. Create the environment:

```bash
python -m venv .venv
.venv\Scripts\activate          # Windows  (Linux/macOS: source .venv/bin/activate)
pip install -r requirements.txt
python -m pytest -q             # almost everything is red - that is normal
```

The data (`data/winequality-red.csv` and `-white.csv`, 6,497 wines, CC BY 4.0) is already in the folder.

3. Every empty function says `raise NotImplementedError("stage N")`. Do them stage by stage.
4. Stuck? [`06_solve/`](../06_solve/README.md) has every function: the problem, the test and the
   solution (hidden until you click).

## Rules for the whole project

- Copies are found **before** any split, and never train.
- Everything learned - the scaler, k, p, alpha, the weights, the network - comes from the
  training part of a fold. The outer test fold is touched once, to score.
- `ml/` and `data_access/` never import tkinter; `socket` only in the server and the client.
- The bundle is JSON with sha256 - never pickle. The feature order is checked by name.
- All SQL uses `?` parameters. All settings are in `config.py`.
- Commit to git at the end of every working day.
