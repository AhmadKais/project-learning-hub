# 12 · PhishGuard - start here

**Student:** Liraz Dakseh · **Track:** machine learning · **Core algorithms:** a URL parser
(RFC 3986), 18 engineered features, logistic regression written from scratch (forward, loss,
gradient, update), a random forest to compare, a threshold chosen by a precision policy

## The problem in one paragraph

A link arrives by SMS or chat. PhishGuard reads **only the address** - it never visits it - and
says whether it is a phishing site, how sure it is, and why ("the address contains @ - the real
site is after it"). Blacklists only know a site after it was reported; PhishGuard judges a URL
nobody has seen. The traps that make it a real project: attackers hide the real host, the data
must be split **by domain** or the result is a lie, and a false alarm and a miss cost different
things. The system has three programs - training, a TLS scan server and a Tkinter app - and one
computer is enough to run them all.

## What is in this folder

| Folder | What | How to use it |
|---|---|---|
| [`01_theory/`](01_theory/00_intro.md) | 8 short chapters with examples you can do by hand | read one before each stage |
| [`02_examples/`](02_examples) | 4 notebooks on the real URLs | Run All, then change numbers and run again |
| [`03_exercises/`](03_exercises/exercises.py) | 14 small functions + tests + `solutions.py` | `pytest test_exercises.py -k ex01 -v` |
| [`04_build/`](04_build/README.md) | the 8 stages of your proposal, one page each | your plan for the year |
| [`05_defence/`](05_defence/questions.md) | 42 questions and answers | test yourself every few weeks |
| [`06_solve/`](06_solve/README.md) | all 52 functions: problem, test, hidden solution; [the finished project](06_solve/FINISHED.md) with screenshots | when you are stuck |
| [`07_guide/`](07_guide/README.md) | how to run everything, every feature, every file and the ready-made code explained | when you run, demo or defend the project |
| [`starter/`](starter) | **your project**: every file, the important functions empty | copy it and fill it |
| [`solution/`](solution) | the full working project | compare after you finish a stage |

## The learning path

| Stage | Read (`01_theory/`) | Run (`02_examples/`) | Exercises | Build ([`04_build/`](04_build/README.md)) |
|---|---|---|---|---|
| 1 | 00, 01 | 01 (first half) | ex01-ex03 | the URL parser |
| 2 | 02 | 02 | ex06 | data, split by domain |
| 3 | 03 | 01, 02 (histograms) | ex04, ex05, ex07 | 18 features, scaler |
| 4 | 04 | 03 (first half) | ex08-ex10 | logistic regression |
| 5 | 05 | 03 (second half) | ex11-ex12 | callbacks, tuning, forest |
| 6 | 06 | 04 | ex13-ex14 | threshold, explanation, bundle |
| 7a | 07 | - | - | database |
| 7b | 07 | - | - | server, client, screens |
| 8 | all | all again | - | final test, the book, the defence |

## Your lessons (general, with pictures and videos)

| Lesson | Before stage |
|---|---|
| [18 URL features and entropy](../lessons/18_url_features_entropy/LESSON.md) and the [glossary](../lessons/GLOSSARY.md) | 1 |
| [05 Cross-validation and leakage](../lessons/05_cross_validation_leakage/LESSON.md) | 2 |
| [02 Feature scaling](../lessons/02_feature_scaling/LESSON.md) | 3 |
| [00 The maths toolkit](../lessons/00_math_toolkit/LESSON.md) · [12 Logistic regression](../lessons/12_logistic_regression/LESSON.md) | 4 |
| [24 Training in practice](../lessons/24_training_in_practice/LESSON.md) · [13 Trees and forests](../lessons/13_trees_forests/LESSON.md) · [03 Metrics](../lessons/03_confusion_matrix_metrics/LESSON.md) | 5 |
| [04 Threshold and ROC](../lessons/04_threshold_roc/LESSON.md) · [17 Feature weights](../lessons/17_feature_weights/LESSON.md) | 6 |
| [33 Databases](../lessons/33_databases/LESSON.md) · [31 TCP framing](../lessons/31_tcp_framing/LESSON.md) · [32 Threads and locks](../lessons/32_threads_locks/LESSON.md) · [38 Passwords, keys and TLS](../lessons/38_passwords_keys_tls/LESSON.md) | 7a, 7b |

## Setup (once)

From the repo root (a Windows problem? see the table in [`00_common`](../00_common/README.md#3-create-the-environment-once)):

```bash
python -m venv .venv
.venv\Scripts\activate             # Windows (Linux/macOS: source .venv/bin/activate)
pip install -r requirements.txt
```

The URLs are already in `solution/data/` and `starter/data/`. Open a notebook from
`02_examples/`, choose the `.venv` kernel, Run All.

## The goals you promised in the proposal

| Goal | Target | The solution got (test / 5 splits) |
|---|---|---|
| precision | >= 0.90 | logistic 0.890 / 0.845, forest 0.922 / 0.883 |
| recall | >= 0.55 logistic, >= 0.70 forest | 0.567 / 0.616, 0.689 / 0.811 |
| AUC | >= 0.85 logistic, >= 0.92 forest | 0.855 / 0.849, 0.919 / 0.926 |
| ours vs scikit-learn | gap < 0.01 | 0.003 |
| gradient check | gap < 1e-5 | yes |
| scan time | < 50 ms | about 0.2 ms |
