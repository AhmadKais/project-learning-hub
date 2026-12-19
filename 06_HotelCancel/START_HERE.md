# 06 · HotelCancel - start here

**Student:** Eran Nijm · **Track:** machine learning · **Core algorithms:** leak check, split by
time, logistic regression and a small neural network written from scratch (forward, backward,
update), a threshold chosen by money cost

## The problem in one paragraph

A booking arrives at a hotel. HotelCancel says how likely it is to be **cancelled**, and why,
so the hotel can overbook carefully, ask for a deposit or send a reminder. The data is real:
119,390 bookings of two hotels in Portugal (2015-2017). Three traps make it a real ML project:
a column that **leaks** the answer, a world that **changes in time** (so we test on the future),
and two mistakes with **different prices** (an empty room vs. a guest without a room).
The system has two parts - a training station and a TLS server used by the reception - which
run as separate programs (one computer is enough).

## What is in this folder

| Folder | What | How to use it |
|---|---|---|
| [`01_theory/`](01_theory/00_intro.md) | 8 short chapters with examples you can do by hand | read one before each stage |
| [`02_examples/`](02_examples) | 4 notebooks on the real data | Run All, then change numbers and run again |
| [`03_exercises/`](03_exercises/exercises.py) | 14 small functions + tests + `solutions.py` | `pytest test_exercises.py -k ex01 -v` |
| [`04_build/`](04_build/README.md) | the 7 stages of your proposal, one page each | your plan for the year |
| [`05_defence/`](05_defence/questions.md) | 42 questions and answers | test yourself every few weeks |
| [`06_solve/`](06_solve/README.md) | all 66 functions: problem, test, hidden solution; [the finished project](06_solve/FINISHED.md) with screenshots | when you are stuck |
| [`07_guide/`](07_guide/README.md) | how to run everything, every feature, every file and the ready-made code explained | when you run, demo or defend the project |
| [`starter/`](starter) | **your project**: every file, the important functions empty | copy it and fill it |
| [`solution/`](solution) | the full working project | compare after you finish a stage |

## The learning path

Do the rows in order. Each row ends with something to show your teacher.

| Stage | Read (`01_theory/`) | Run (`02_examples/`) | Exercises | Build ([`04_build/`](04_build/README.md)) |
|---|---|---|---|---|
| 1 | 00, 01 | 01 | ex01-ex03 | load the data, the leak check |
| 2 | 02, 03 | 02 | ex04-ex07 | split by time, Encoder |
| 3 | 04 | 03 | ex08-ex11 | logistic regression, metrics, trainer |
| 4 | 05 | 04 (first half) | ex14 | network, callbacks, tuning |
| 5 | 06 | 04 (second half) | ex12-ex13 | threshold, reasons, the whole run |
| 6a | 07 | - | - | checked bundle, database, passwords |
| 6b | 07 | - | - | server, client, the whole system |
| 7 | all | all again | - | the book and the defence |

## Your lessons (general, with pictures and videos)

| Lesson | Before stage |
|---|---|
| [00 The maths toolkit](../lessons/00_math_toolkit/LESSON.md) and the [glossary](../lessons/GLOSSARY.md) | 1 |
| [05 Cross-validation and leakage](../lessons/05_cross_validation_leakage/LESSON.md) | 1-2 |
| [02 Feature scaling](../lessons/02_feature_scaling/LESSON.md) | 2 |
| [12 Logistic regression](../lessons/12_logistic_regression/LESSON.md) | 3 |
| [03 Confusion matrix and metrics](../lessons/03_confusion_matrix_metrics/LESSON.md) | 3 |
| [20 Neurons](../lessons/20_neurons_softmax/LESSON.md) · [21 Backprop](../lessons/21_backprop_optimizers/LESSON.md) · [24 Training in practice](../lessons/24_training_in_practice/LESSON.md) | 4 |
| [04 Threshold and ROC](../lessons/04_threshold_roc/LESSON.md) · [17 Feature weights](../lessons/17_feature_weights/LESSON.md) | 5 |
| [31 TCP framing](../lessons/31_tcp_framing/LESSON.md) · [32 Threads and locks](../lessons/32_threads_locks/LESSON.md) · [33 Databases](../lessons/33_databases/LESSON.md) · [38 Passwords, keys and TLS](../lessons/38_passwords_keys_tls/LESSON.md) | 6a, 6b |

## Setup (once)

From the repo root (a Windows problem? see the table in [`00_common`](../00_common/README.md#3-create-the-environment-once)):

```bash
python -m venv .venv
.venv\Scripts\activate             # Windows (Linux/macOS: source .venv/bin/activate)
pip install -r requirements.txt
cd 06_HotelCancel/solution && python download_data.py
```

Open a notebook from `02_examples/`, choose the `.venv` kernel, Run All.

## The goals you promised in the proposal

| Goal | Target | The solution got |
|---|---|---|
| AUC, test by time | >= 0.85 | 0.862 logistic, 0.872 network |
| better than the simple rule | +15 points | +18.4 |
| leak check | no column above 98% | yes, after removing 5 columns |
| gradient check | gap < 1e-5 | yes |
| answer time | < 100 ms | about 16 ms |
