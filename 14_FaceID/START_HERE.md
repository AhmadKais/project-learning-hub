# 14 · FaceID - start here

**Student:** Ryan Raed · **Track:** machine learning · **Core algorithms:** PCA with the Gram
trick and power iteration (eigenfaces), softmax regression written from scratch (forward, loss,
gradient, update), a reject rule for strangers and for things that are not faces

## The problem in one paragraph

A photo of a face arrives from a camera or a file. FaceID says who it is out of a closed list of
people - or "Unknown person", or "Not a face" - and shows how the model sees the face. A photo
is 4,096 numbers but each person has only 6 training photos, so PCA first reduces it to 50
numbers (the eigenfaces), and a softmax classifier learns from those. The traps that make it a
real project: the eigenvectors of a 4,096 x 4,096 matrix (the Gram trick), a classifier that
always names someone (thresholds chosen with people the model never saw), and privacy - faces
are biometric data. The system has three programs: training, a TLS server and an entry station.
One computer is enough to run them all.

## What is in this folder

| Folder | What | How to use it |
|---|---|---|
| [`01_theory/`](01_theory/00_intro.md) | 8 short chapters with examples you can do by hand | read one before each stage |
| [`02_examples/`](02_examples) | 4 notebooks on the real faces | Run All, then change numbers and run again |
| [`03_exercises/`](03_exercises/exercises.py) | 14 small functions + tests + `solutions.py` | `pytest test_exercises.py -k ex01 -v` |
| [`04_build/`](04_build/README.md) | the 7 stages of your proposal, one page each | your plan for the year |
| [`05_defence/`](05_defence/questions.md) | 42 questions and answers | test yourself every few weeks |
| [`06_solve/`](06_solve/README.md) | all 53 functions: problem, test, hidden solution; [the finished project](06_solve/FINISHED.md) with screenshots | when you are stuck |
| [`ADD_YOUR_PHOTOS.md`](ADD_YOUR_PHOTOS.md) | how to add yourself (with consent), train, deploy and test 8 of 10 | after stage 7 |
| [`07_guide/`](07_guide/README.md) | how to run everything, every feature, every file and the ready-made code explained | when you run, demo or defend the project |
| [`starter/`](starter) | **your project**: every file, the important functions empty | copy it and fill it |
| [`solution/`](solution) | the full working project | compare after you finish a stage |

## The learning path

| Stage | Read (`01_theory/`) | Run (`02_examples/`) | Exercises | Build ([`04_build/`](04_build/README.md)) |
|---|---|---|---|---|
| 1 | 00, 01 | 01 | ex01-ex03 | load, prepare, split per person |
| 2 | 02, 03 | 02 | ex04-ex09 | PCA, power iteration |
| 3 | 04, 05 | 03 (first half) | ex10-ex12 | softmax, callbacks |
| 4 | 06 | 03 (end), 04 | ex13-ex14 | tuning, strangers, reject rule |
| 5 | 01 (end), 07 | - | - | face cutter, consent |
| 6a | 07 | - | - | bundle, database, passwords |
| 6b | 07 | - | - | TLS server and client |
| 7 | all | all again | - | windows, final test, the book |

## Your lessons (general, with pictures and videos)

| Lesson | Before stage |
|---|---|
| [19 Images as numbers](../lessons/19_images_as_numbers/LESSON.md) · [05 Cross-validation and leakage](../lessons/05_cross_validation_leakage/LESSON.md) | 1 |
| [00 The maths toolkit](../lessons/00_math_toolkit/LESSON.md) · [34 PCA and eigenfaces](../lessons/34_pca_eigenfaces/LESSON.md) | 2 |
| [20 Neurons and softmax](../lessons/20_neurons_softmax/LESSON.md) · [21 Backprop](../lessons/21_backprop_optimizers/LESSON.md) · [24 Training in practice](../lessons/24_training_in_practice/LESSON.md) | 3 |
| [04 Threshold and ROC](../lessons/04_threshold_roc/LESSON.md) · [03 Metrics](../lessons/03_confusion_matrix_metrics/LESSON.md) · [15 k-NN](../lessons/15_knn/LESSON.md) | 4 |
| [25 Face detection with Haar](../lessons/25_face_detection_haar/LESSON.md) | 5 |
| [33 Databases](../lessons/33_databases/LESSON.md) · [31 TCP framing](../lessons/31_tcp_framing/LESSON.md) · [32 Threads and locks](../lessons/32_threads_locks/LESSON.md) · [38 Passwords, keys and TLS](../lessons/38_passwords_keys_tls/LESSON.md) | 6a, 6b |

## Setup (once)

From the repo root (a Windows problem? see the table in [`00_common`](../00_common/README.md#3-create-the-environment-once)):

```bash
python -m venv .venv
.venv\Scripts\activate             # Windows (Linux/macOS: source .venv/bin/activate)
pip install -r requirements.txt
cd 14_FaceID/solution
python download_data.py            # the dataset is downloaded, not stored in this repository
```

Open a notebook from `02_examples/`, choose the `.venv` kernel, Run All.

## The goals you promised in the proposal

| Goal | Target | The solution got |
|---|---|---|
| accuracy, 40 people | >= 88% | 93.8% (93.2% ± 0.6 over 5 splits) |
| strangers rejected / known accepted | >= 80% / >= 85% | 96% / 88% (86% ± 11 / 89% ± 5 over 5 splits) |
| power iteration vs numpy | gap < 1e-6 | 8e-16 to 5e-7 |
| gradient check | gap < 1e-6 | yes |
| your own face | >= 8 of 10 new photos | yours to measure |
| server time | < 200 ms | 16 ms |
