# 09 · MatchPredict - start here

**Student:** Dani Fares · **Track:** machine learning · **Core algorithms:** Elo ratings (online
gradient descent on the logistic loss), softmax regression trained with gradient descent, Monte
Carlo tournament simulation - all written from scratch

## The problem in one paragraph

A sports journalist asks: **Israel plays Norway at home - what are the chances?** Your program
answers with three probabilities: home win, draw, away win. Behind them, every national team has
an Elo rating built from 50,093 matches since 1872; the gap between two ratings goes into a
softmax model that you train with gradient descent. The same probabilities let you play a whole
World Cup 10,000 times and give every team its chance to win. The hard parts are honesty in time
(a match is predicted only from matches before it), scoring probabilities (log loss and
calibration, not only accuracy), and explaining why 60% is a good result in a sport this random.
The system has two parts - a training station, and a TLS server for the journalists - which run
as separate programs (one computer is enough).

## What is in this folder

| Folder | What | How to use it |
|---|---|---|
| [`01_theory/`](01_theory/00_intro.md) | 8 short chapters with examples you can do by hand | read one before each stage |
| [`02_examples/`](02_examples) | 4 notebooks on the real matches | Run All, then change numbers and run again |
| [`03_exercises/`](03_exercises/exercises.py) | 14 small functions + tests + `solutions.py` | `pytest test_exercises.py -k ex01 -v` |
| [`04_build/`](04_build/README.md) | the 7 stages of your proposal, one page each | your plan for the year |
| [`05_defence/`](05_defence/questions.md) | 43 questions and answers | test yourself every few weeks |
| [`06_solve/`](06_solve/README.md) | all 49 functions: problem, test, hidden solution; [the finished project](06_solve/FINISHED.md) with screenshots | when you are stuck |
| [`07_guide/`](07_guide/README.md) | how to run everything, every feature, every file and the ready-made code explained | when you run, demo or defend the project |
| [`starter/`](starter) | **your project**: every file, the important functions empty | copy it and fill it |
| [`solution/`](solution) | the full working project | compare after you finish a stage |

## The learning path

| Stage | Read (`01_theory/`) | Run (`02_examples/`) | Exercises | Build ([`04_build/`](04_build/README.md)) |
|---|---|---|---|---|
| 1 | 00, 01 | 01 | ex01-ex03 | read, check, merge names, split by years |
| 2 | 02 | 02 | ex04-ex06 | Elo |
| 3 | 03 | 03 (first half) | ex07-ex09 | softmax with gradient descent |
| 4 | 04, 05 | 03, 04 (first part) | ex10-ex12 | baselines, scores, calibration, the grid |
| 5 | 06 | 04 | ex13-ex14 | the tournament simulation |
| 6a | 07 | - | - | bundle, predictor, database, login |
| 6b | 07 | - | - | TLS server and client |
| 7 | all | all again | - | the windows, the book |

## Your lessons (general, with pictures and videos)

| Lesson | Before stage |
|---|---|
| [01 What is learning](../lessons/01_what_is_learning/LESSON.md) · [05 Cross-validation and leakage](../lessons/05_cross_validation_leakage/LESSON.md) | 1 |
| [12 Logistic regression](../lessons/12_logistic_regression/LESSON.md) · [35 Elo ratings](../lessons/35_elo_ratings/LESSON.md) | 2 |
| [20 Neurons and softmax](../lessons/20_neurons_softmax/LESSON.md) · [21 Backprop](../lessons/21_backprop_optimizers/LESSON.md) · [24 Training in practice](../lessons/24_training_in_practice/LESSON.md) | 3 |
| [03 Metrics](../lessons/03_confusion_matrix_metrics/LESSON.md) · [14 Calibration](../lessons/14_svm_calibration/LESSON.md) · [37 Fairness by group](../lessons/37_fairness_by_group/LESSON.md) | 4 |
| [36 Monte Carlo](../lessons/36_monte_carlo/LESSON.md) | 5 |
| [33 Databases](../lessons/33_databases/LESSON.md) · [38 Passwords, keys and TLS](../lessons/38_passwords_keys_tls/LESSON.md) | 6a |
| [31 TCP framing](../lessons/31_tcp_framing/LESSON.md) · [32 Threads and locks](../lessons/32_threads_locks/LESSON.md) | 6b |

## Setup (once)

From the repo root (a Windows problem? see the table in [`00_common`](../00_common/README.md#3-create-the-environment-once)):

```bash
python -m venv .venv
.venv\Scripts\activate             # Windows (Linux/macOS: source .venv/bin/activate)
pip install -r requirements.txt
```

Open a notebook from `02_examples/`, choose the `.venv` kernel, Run All. The match file is already
in `solution/data/` and `starter/data/`.

## The goals you promised in the proposal

| Goal | Target | The solution got |
|---|---|---|
| Elo against a hand calculation | the same on 5 matches | yes |
| gradient check (softmax) | gap < 1e-6 | about 1e-11 |
| log loss on 2020 on | ≤ 0.90 (frequencies 1.05) | 0.873 |
| accuracy | ≥ 57% | 60.4% |
| calibration by continent | measured and written | Africa 0.926 … South America 0.790 |
| 10,000 tournaments | < 10 s | 2.3 s |
| one prediction | < 10 ms | 0.03 ms (0.3 ms through the server) |

Predictions are for learning and journalism only - not for betting.
