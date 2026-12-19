# 13 · WineGrader - start here

**Student:** Seif Ferro · **Track:** machine learning · **Core algorithms:** k-nearest neighbours
written from scratch (scaling, weighted Minkowski distance, a vote that lifts the rare grade, a
k-d tree, learned feature weights, nested cross-validation), and softmax regression and a small
neural network trained with backpropagation

## The problem in one paragraph

A wine laboratory measures 11 things about a wine and knows its colour. Your program answers:
**is this wine low, medium or high - and why?** The "why" is the five most similar wines that
experts already tasted. That is k-NN. The hard parts are what "similar" means when one feature is
0.05 and another 440 (scaling, weights), how the votes count when good wines are rare, how to
search fast (a k-d tree - and measuring whether it pays), and how to measure honestly (1,177
exact copies, nested cross-validation). Softmax and a small network are the "eager" models you
compare against. The system has two parts: training, and a TLS server for the lab. They are
separate programs - one computer is enough to run them all.

## What is in this folder

| Folder | What | How to use it |
|---|---|---|
| [`01_theory/`](01_theory/00_intro.md) | 9 short chapters with examples you can do by hand | read one before each stage |
| [`02_examples/`](02_examples) | 4 notebooks on the real wines | Run All, then change numbers and run again |
| [`03_exercises/`](03_exercises/exercises.py) | 14 small functions + tests + `solutions.py` | `pytest test_exercises.py -k ex01 -v` |
| [`04_build/`](04_build/README.md) | the 8 stages of your proposal, one page each | your plan for the year |
| [`05_defence/`](05_defence/questions.md) | 42 questions and answers | test yourself every few weeks |
| [`06_solve/`](06_solve/README.md) | all 61 functions: problem, test, hidden solution; [the finished project](06_solve/FINISHED.md) with screenshots | when you are stuck |
| [`07_guide/`](07_guide/README.md) | how to run everything, every feature, every file and the ready-made code explained | when you run, demo or defend the project |
| [`starter/`](starter) | **your project**: every file, the important functions empty | copy it and fill it |
| [`solution/`](solution) | the full working project | compare after you finish a stage |

## The learning path

| Stage | Read (`01_theory/`) | Run (`02_examples/`) | Exercises | Build ([`04_build/`](04_build/README.md)) |
|---|---|---|---|---|
| 1 | 00, 01 | 01 (first half) | ex01-ex02 | read, check, copies, the wines table |
| 2 | 01 | 01 | - | the data chapter |
| 3 | 02 | 02 (first part) | ex03-ex05 | scalers, distance, linear search |
| 4 | 03, 05 (first half) | 02 | ex06-ex09 | k-NN, baselines, scores, folds |
| 5 | 04 | 03 (first part) | ex10-ex11 | the k-d tree |
| 6 | 05, 06 | 03 | ex12 | tuning, callbacks, learned weights |
| 6b | 07 | 04 | ex13-ex14 | softmax, the network, nested CV |
| 7a | 08 | - | - | bundle, grading service, database |
| 7b | 08 | - | - | TLS server, client, windows |
| 8 | all | all again | - | the measurements, the book |

## Your lessons (general, with pictures and videos)

| Lesson | Before stage |
|---|---|
| [33 Databases](../lessons/33_databases/LESSON.md) · [01 What is learning](../lessons/01_what_is_learning/LESSON.md) | 1, 2 |
| [02 Feature scaling](../lessons/02_feature_scaling/LESSON.md) · [08 Vectors](../lessons/08_vectors_cosine/LESSON.md) | 3 |
| [15 k-NN](../lessons/15_knn/LESSON.md) · [03 Metrics](../lessons/03_confusion_matrix_metrics/LESSON.md) · [05 Cross-validation and leakage](../lessons/05_cross_validation_leakage/LESSON.md) | 4 |
| [16 The k-d tree](../lessons/16_kdtree/LESSON.md) | 5 |
| [17 Feature weights](../lessons/17_feature_weights/LESSON.md) | 6 |
| [20 Neurons and softmax](../lessons/20_neurons_softmax/LESSON.md) · [21 Backprop](../lessons/21_backprop_optimizers/LESSON.md) · [24 Training in practice](../lessons/24_training_in_practice/LESSON.md) | 6b |
| [31 TCP framing](../lessons/31_tcp_framing/LESSON.md) · [32 Threads and locks](../lessons/32_threads_locks/LESSON.md) · [38 Passwords, keys and TLS](../lessons/38_passwords_keys_tls/LESSON.md) | 7b |

## Setup (once)

From the repo root (a Windows problem? see the table in [`00_common`](../00_common/README.md#3-create-the-environment-once)):

```bash
python -m venv .venv
.venv\Scripts\activate             # Windows (Linux/macOS: source .venv/bin/activate)
pip install -r requirements.txt
```

Open a notebook from `02_examples/`, choose the `.venv` kernel, Run All. The wine files are
already in `solution/data/` and `starter/data/`.

## The goals you promised in the proposal

| Goal | Target | The solution got |
|---|---|---|
| macro-F1, nested | ≥ 0.55 | 0.582 ± 0.017 |
| recall of high wines | ≥ 0.55 | 0.579 |
| over "always medium" | ≥ 10 points accuracy | 15 points |
| over the class centres | ≥ 0.05 macro-F1 | +0.09 |
| k-d tree with 4 features | < 25% of the wines | 20% |
| gradient check | gap < 1e-6 | yes |
| time per wine | < 20 ms | 0.7 ms (1.4 ms through the server) |
| nested CV | < 10 minutes | 2.6 minutes |
