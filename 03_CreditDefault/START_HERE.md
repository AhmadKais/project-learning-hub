# 03 · CreditDefault - start here

**Student:** Kosai Badreih · **Track:** machine learning · **Core algorithms:** logistic regression
and a small neural network (one hidden layer), both trained with gradient descent and written from
scratch with numpy; a threshold chosen by cost; a fairness check

## The problem in one paragraph

A bank has 30,000 credit-card customers and a few agents who can phone them. **Whom do we call
first?** Your program gives every customer the chance he will not pay next month, and builds a
risk list - the riskiest 10%, sorted, each with three reasons in the agent's words ("2 months late
now", "late payments are growing"). The hard parts are that only 22% do not pay (so "everyone
pays" is right 77% of the time and accuracy means almost nothing), choosing the threshold by what
a call and a lost debt really cost, and checking that the model is fair to men and women, young
and old. The system has two parts - a training station, and a TLS server for the agents - which run as
separate programs (one computer is enough).

## What is in this folder

| Folder | What | How to use it |
|---|---|---|
| [`01_theory/`](01_theory/00_intro.md) | 8 short chapters with examples you can do by hand | read one before each stage |
| [`02_examples/`](02_examples) | 4 notebooks on the real customers | Run All, then change numbers and run again |
| [`03_exercises/`](03_exercises/exercises.py) | 14 small functions + tests + `solutions.py` | `pytest test_exercises.py -k ex01 -v` |
| [`04_build/`](04_build/README.md) | the 7 stages of your proposal, one page each | your plan for the year |
| [`05_defence/`](05_defence/questions.md) | 45 questions and answers | test yourself every few weeks |
| [`06_solve/`](06_solve/README.md) | all 44 functions: problem, test, hidden solution; [the finished project](06_solve/FINISHED.md) with screenshots | when you are stuck |
| [`07_guide/`](07_guide/README.md) | how to run everything, every feature, every file and the ready-made code explained | when you run, demo or defend the project |
| [`starter/`](starter) | **your project**: every file, the important functions empty | copy it and fill it |
| [`solution/`](solution) | the full working project | compare after you finish a stage |

## The learning path

| Stage | Read (`01_theory/`) | Run (`02_examples/`) | Exercises | Build ([`04_build/`](04_build/README.md)) |
|---|---|---|---|---|
| 1 | 00, 01 | 01 (first half) | ex01-ex03 | read and check the customers, the analysis |
| 2 | 02 | 01 | ex04-ex06 | signed log, one-hot, trend, scaling |
| 3 | 03 | 02 | ex07-ex09 | logistic regression from scratch, AUC |
| 4 | 04 | 03 | ex10-ex12 | the threshold by cost, callbacks, tuning |
| 5 | 05, 06 | 04 | ex13-ex14 | the network, class weights, fairness, reasons |
| 6a | 07 | - | - | bundle, scoring service, database, login |
| 6b | 07 | - | - | TLS server and client |
| 7 | all | all again | - | the windows, the book |

## Your lessons (general, with pictures and videos)

| Lesson | Before stage |
|---|---|
| [01 What is learning](../lessons/01_what_is_learning/LESSON.md) · [05 Cross-validation and leakage](../lessons/05_cross_validation_leakage/LESSON.md) | 1 |
| [02 Feature scaling](../lessons/02_feature_scaling/LESSON.md) | 2 |
| [12 Logistic regression](../lessons/12_logistic_regression/LESSON.md) · [21 Backprop](../lessons/21_backprop_optimizers/LESSON.md) | 3 |
| [03 Metrics](../lessons/03_confusion_matrix_metrics/LESSON.md) · [04 Threshold and ROC](../lessons/04_threshold_roc/LESSON.md) · [24 Training in practice](../lessons/24_training_in_practice/LESSON.md) | 4 |
| [20 Neurons](../lessons/20_neurons_softmax/LESSON.md) · [17 Feature weights](../lessons/17_feature_weights/LESSON.md) · [37 Fairness by group](../lessons/37_fairness_by_group/LESSON.md) | 5 |
| [33 Databases](../lessons/33_databases/LESSON.md) · [38 Passwords, keys and TLS](../lessons/38_passwords_keys_tls/LESSON.md) | 6a |
| [31 TCP framing](../lessons/31_tcp_framing/LESSON.md) · [32 Threads and locks](../lessons/32_threads_locks/LESSON.md) | 6b |

## Setup (once)

From the repo root (a Windows problem? see the table in [`00_common`](../00_common/README.md#3-create-the-environment-once)):

```bash
python -m venv .venv
.venv\Scripts\activate             # Windows (Linux/macOS: source .venv/bin/activate)
pip install -r requirements.txt
```

Open a notebook from `02_examples/`, choose the `.venv` kernel, Run All. The customers file is
already in `solution/data/` and `starter/data/`.

## The goals you promised in the proposal

| Goal | Target | The solution got |
|---|---|---|
| gradient check | relative gap < 1e-5 | about 1e-9 |
| logistic AUC | ≥ 0.74 | 0.7531 (test) |
| network AUC | ≥ 0.76 | 0.7758 (test) |
| our logistic vs scikit-learn | gap < 0.01 | 0.0002 |
| errors by sex | measured and reported | FPR gap 9.0% with sex, 2.4% without - sex, age, marriage left out |

The risk list is for planning calls, not for refusing anyone credit.
