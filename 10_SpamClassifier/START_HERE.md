# 10 · SpamClassifier - start here

**Student:** Laith Halabi · **Track:** machine learning · **Core algorithms:** TF-IDF with word
pairs, Naive Bayes and logistic regression written from scratch, a threshold chosen by a
precision floor, 5-fold cross-validation

## The problem in one paragraph

SpamClassifier reads an SMS or an e-mail and says **spam or ham, how sure it is, and why**
("mainly because of: claim, prize, call"). The two mistakes do not cost the same: hiding a
real message is much worse than letting one spam through, so the system promises
precision >= 0.98. The data is real: 5,574 labelled SMS (UCI, CC BY 4.0). The system has three
programs - the training, a TLS classification server and a Tkinter app with three tabs - and
one computer is enough to run them all. The users' "this verdict is wrong" clicks become training data for the next
model.

## What is in this folder

| Folder | What | How to use it |
|---|---|---|
| [`01_theory/`](01_theory/00_intro.md) | 8 short chapters with examples you can do by hand | read one before each stage |
| [`02_examples/`](02_examples) | 4 notebooks on the real messages | Run All, then change numbers and run again |
| [`03_exercises/`](03_exercises/exercises.py) | 14 small functions + tests + `solutions.py` | `pytest test_exercises.py -k ex01 -v` |
| [`04_build/`](04_build/README.md) | the 8 stages of your proposal, one page each | your plan for the year |
| [`05_defence/`](05_defence/questions.md) | 42 questions and answers | test yourself every few weeks |
| [`06_solve/`](06_solve/README.md) | all 47 functions: problem, test, hidden solution; [the finished project](06_solve/FINISHED.md) with screenshots | when you are stuck |
| [`07_guide/`](07_guide/README.md) | how to run everything, every feature, every file and the ready-made code explained | when you run, demo or defend the project |
| [`starter/`](starter) | **your project**: every file, the important functions empty | copy it and fill it |
| [`solution/`](solution) | the full working project | compare after you finish a stage |

## The learning path

Do the rows in order. Each row ends with something to show your teacher.

| Stage | Read (`01_theory/`) | Run (`02_examples/`) | Exercises | Build ([`04_build/`](04_build/README.md)) |
|---|---|---|---|---|
| 1 | 00, 01 | 01 | ex01-ex02 | load, duplicates, stratified split |
| 2 | 02 | 01 (again) | ex03-ex06 | parser, tokenizer, hand features |
| 3 | 03 | 02 | ex07-ex08 | TF-IDF |
| 4 | 04 | 03 | ex09-ex10 | Naive Bayes |
| 5 | 05 | 04 (first half) | ex11-ex12 | logistic regression, callbacks, metrics |
| 6 | 06 | 04 (second half) | ex13-ex14 | threshold, 5-fold CV, bundle |
| 7a | 07 | - | - | database, presenter |
| 7b | 07 | - | - | server, the app talking to it |
| 8 | all | all again | - | final test, the book, the defence |

## Your lessons (general, with pictures and videos)

| Lesson | Before stage |
|---|---|
| [00 The maths toolkit](../lessons/00_math_toolkit/LESSON.md) and the [glossary](../lessons/GLOSSARY.md) | 1 |
| [05 Cross-validation and leakage](../lessons/05_cross_validation_leakage/LESSON.md) | 1 |
| [06 Text preprocessing](../lessons/06_text_preprocessing/LESSON.md) | 2 |
| [07 TF-IDF](../lessons/07_tfidf/LESSON.md) · [02 Feature scaling](../lessons/02_feature_scaling/LESSON.md) | 3 |
| [11 Naive Bayes](../lessons/11_naive_bayes/LESSON.md) · [17 Feature weights](../lessons/17_feature_weights/LESSON.md) | 4 |
| [12 Logistic regression](../lessons/12_logistic_regression/LESSON.md) · [03 Metrics](../lessons/03_confusion_matrix_metrics/LESSON.md) · [24 Training in practice](../lessons/24_training_in_practice/LESSON.md) | 5 |
| [04 Threshold and ROC](../lessons/04_threshold_roc/LESSON.md) | 6 |
| [33 Databases](../lessons/33_databases/LESSON.md) · [31 TCP framing](../lessons/31_tcp_framing/LESSON.md) · [32 Threads and locks](../lessons/32_threads_locks/LESSON.md) · [38 Passwords, keys and TLS](../lessons/38_passwords_keys_tls/LESSON.md) | 7a, 7b |

## Setup (once)

From the repo root (a Windows problem? see the table in [`00_common`](../00_common/README.md#3-create-the-environment-once)):

```bash
python -m venv .venv
.venv\Scripts\activate             # Windows (Linux/macOS: source .venv/bin/activate)
pip install -r requirements.txt
```

The messages are already in `solution/data/` and `starter/data/`. Open a notebook from
`02_examples/`, choose the `.venv` kernel, Run All.

## The goals you promised in the proposal

| Goal | Target | The solution got |
|---|---|---|
| precision (test) | >= 0.98 | Naive Bayes 0.979 (2 false alarms), logistic regression 0.989 |
| recall / F1 (test) | >= 0.85 / >= 0.90 | 0.949 / 0.964 (Naive Bayes) |
| F1 std over 5 folds | <= 0.03 | 0.012 |
| Naive Bayes = sklearn | within 1e-9 | yes |
| gradient check | gap <= 1e-6 | yes |
| answer time | <= 50 ms | about 1.5 ms |
