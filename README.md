# Project Learning Hub — Software Engineering, Grade 14, 2026–2027

Atid – Western Galilee · Ministry of Education final project (questionnaire 714918)

Everything you need to **understand and build** your final project: the theory and the maths with examples
done by hand, notebooks on the real data, exercises with automatic tests, a stage-by-stage build guide, your
project's **starter** code and a full working **solution** to compare with.

## Find your folder

| # | Project | Student | Core algorithms |
|---|---|---|---|
| 03 | [CreditDefault](03_CreditDefault/START_HERE.md) | Kosai Badreih | signed log and trend features, logistic regression and a small network from scratch, threshold by cost, class weights tested, fairness with and without sex / age / marriage, three reasons per customer |
| 06 | [HotelCancel](06_HotelCancel/START_HERE.md) | Eran Nijm | leak check, split by time, logistic regression and a small network from scratch, threshold by cost |
| 09 | [MatchPredict](09_MatchPredict/START_HERE.md) | Dani Fares | Elo ratings as online gradient descent, softmax regression from scratch, log loss and calibration, split by years, Monte Carlo tournaments |
| 10 | [SpamClassifier](10_SpamClassifier/START_HERE.md) | Laith Halabi | TF-IDF with word pairs, Naive Bayes and logistic regression from scratch, precision-floor threshold, 5-fold CV |
| 12 | [PhishGuard](12_PhishGuard/START_HERE.md) | Liraz Dakseh | URL parser (RFC 3986), 18 features, logistic regression from scratch, random forest to compare, split by domain, precision-policy threshold |
| 13 | [WineGrader](13_WineGrader/START_HERE.md) | Seif Ferro | k-NN from scratch: scaling, a vote that lifts the rare grade, a k-d tree (and when it does not pay), learned feature weights, nested cross-validation; softmax and a small network with backprop |
| 14 | [FaceID](14_FaceID/START_HERE.md) | Ryan Raed | eigenfaces: PCA with the Gram trick and power iteration, softmax from scratch, rejecting strangers and non-faces, consent and privacy |

Every project is a complete software-engineering system, not only a model: five layers (views, controllers,
server, data access, ML), a training program and a server talking JSON over **TLS** (separate programs - one
computer is enough), an SQLite database with constraints, hashed passwords or keys, a signed model bundle (never pickle), design patterns
(Strategy, Observer, Repository, MVC ...) and 50-80 automatic tests. Every project was tested on Windows 11 and Linux
(Python 3.12): the tests, every step of its guide, the server and every window.

**Start with [`00_common/`](00_common/README.md)** (30 minutes: clone, install, run a notebook, run the tests), then open your
folder's `START_HERE.md`.

**[`lessons/`](lessons/README.md)** — 30 illustrated lessons (a maths toolkit + one per algorithm or idea, each used by
this year's projects; 9 optional ones in `lessons/extra/`), written so you can **learn alone**: a story, real-world
examples, animations and charts made from real data, diagrams, runnable worked examples, checked videos, exercises with
answers and a one-card summary. Open [`lessons/LESSONS.html`](lessons/LESSONS.html)
to see them all in one page. Your `START_HERE.md` lists your lessons in order, and every lesson ends with
"In your project": the files and functions of each project that use it.

## What every project folder contains

```
NN_Project/
├── START_HERE.md     the problem in one paragraph, the folders, the learning path, your lessons - READ FIRST
├── 01_theory/        short chapters: the ideas and the maths, with examples you can redo on paper
├── 02_examples/      4 Jupyter notebooks on the real data, already run
├── 03_exercises/     exercises.py (you fill it) + test_exercises.py (checks you) + solutions.py
├── 04_build/         the stages of your proposal, one page each: what to build, which tests must pass
├── 05_defence/       exam-style questions with answers
├── 06_solve/         every function: the problem, its test, the hidden solution; FINISHED.md with screenshots
├── 07_guide/         run it step by step (one computer), every feature, every file, the given code explained
├── starter/          YOUR project: every file, the important functions empty
└── solution/         the full working project - compare after you finish a stage
```

The learning loop, for every stage:

0. **See** it — the matching lesson in `lessons/` (pictures and animations first).
1. **Read** the theory chapter — do the hand examples on paper.
2. **Run** the notebook — every cell, top to bottom. Then change numbers and run again.
3. **Solve** the matching exercises until `pytest` is green. Only then look at `solutions.py`.
4. **Build** the stage in `starter/` (`04_build/stage_N.md`) until its tests are green. When one will not go
   green, open that function in `06_solve/`.

## The one rule

The notebooks, `06_solve/` and `solution/` show **one** way to write each function. Your project is yours to
write in `starter/`. **Type your project code yourself; do not paste.** In the defence
you will be asked to explain and change any line of your project, and you can only do that with code you
wrote and understood.

## For the teacher — maintaining this repo

| Tool | What it does |
|---|---|
| `tools/tasks/<project>.txt` | the stages of a project and the functions the student writes in each (`path::function \| what to do`) |
| `python tools/make_starter.py <project>` | makes `starter/` from `solution/`: the task functions become empty |
| `python tools/make_solve.py <project>` | writes `06_solve/`: one page per stage with every task, its test and its solution |
| `python tools/check_stages.py <project>` | proves the stages work: for each stage fills stages 1..k from the solution and runs their tests; then checks the empty starter fails |
| `tools/notebook_src/<project>/*.py` | the notebook sources (plain Python with `# %%` cells) — edit these, not the `.ipynb` |
| `python tools/build_notebooks.py [project]` | converts the sources to `.ipynb`, **runs** them and saves the outputs |
| `python tools/build_lessons.py` | redraws every lesson's pictures / animations / videos and rebuilds `lessons/LESSONS.html` |
| `python tools/lesson_projects.py` | rewrites every lesson's "In your project" table, after checking each file and function in the solutions |
| `python tools/make_resume_data.py` | regenerates the synthetic CVs that the extra lessons 09-10 draw from (`lessons/_data/`) |
| `USE_SOLUTIONS=1 pytest <project>/03_exercises` | checks that the solutions pass their own tests |

Data sources and licences: each project's `04_build/` (the README or the stage that loads the data). The lessons'
data: [`lessons/_data/README.md`](lessons/_data/README.md).
