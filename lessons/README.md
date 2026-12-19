# Lessons — the algorithms of the seven projects, taught with pictures

Thirty-nine lessons: a maths toolkit (Lesson 00) and one lesson per algorithm or idea the projects need. They assume the
students **know no machine learning and are weak in maths**: every lesson starts from a **story** (a person with a real
problem), defines every word before using it, and does every calculation step by step, saying *why* each step is done. Each lesson is built **around pictures and
animations**: the text only explains what you are looking at. Every lesson is also written so a student can **learn it alone**: real-world examples, a runnable worked example, checked videos and graded exercises with answers. Use them to teach in class (projector), and give the
students the same pages to revise from.

**Two helpers for every lesson:** [Lesson 00 — the maths toolkit](00_math_toolkit/LESSON.md) (percentages, averages,
probability, Σ, powers, logarithms, eˣ, slope, distance — with pictures) and the [glossary](GLOSSARY.md) (every term in plain
words).

**The quickest way in:** open [`LESSONS.html`](LESSONS.html) in a browser (all 30 lessons in one page, the animations
play) and press F11. Or open any lesson's `LESSON.md` on GitHub / in VS Code.

## What every lesson contains

| Part | What it is for |
|---|---|
| **In one sentence** | the whole lesson in one line — read it first, and again at the end |
| 🗺️ **The map** | a diagram of the lesson's parts, so you always know where you are |
| **The story** | a person with a real problem (a sommelier, a bank clerk, a football fan …) that the algorithm solves — it returns in every part (📖) |
| **Words you need** | every new term defined *before* it is used, with the story's example |
| 🌍 **Real world** | where you already meet this idea: Gmail, Netflix, face unlock, banks, maps, a supermarket receipt … |
| **Parts, one idea each** | the idea in plain words (🧠), a picture or animation (🖼️), a calculation by hand (✍️), and a quick check with a hidden answer (✅) |
| **Animations** (`figs/*.gif`) | the algorithm *moving*: a filter sliding, a tree growing, a threshold sweeping, a race between threads |
| **Videos** (`videos/*.mp4`) | the same animations for the projector — pause and step with the arrow keys |
| **Diagrams** | flow charts, state diagrams, sequence diagrams and tables drawn with Mermaid (they render on GitHub and in `LESSONS.html`) |
| **Real data** | most pictures and numbers come from the projects' own data: the SMS, the URLs, the wines, the football results, the Olivetti faces |
| 🧪 **Worked example** | a short, **runnable** program that does the lesson's calculation — every printed number was checked |
| **Try it yourself** | 🟢 easy → 🟡 medium → 🔴 hard questions, answers hidden (click to open) |
| **Common mistakes** | what students typically believe, and the truth |
| 📝 **Summary** | the whole lesson on one card — for revision before the defence |
| **Class activities** | unplugged games (human k-NN, paper convolution, be-the-cascade …), predict-then-run, break-it-on-purpose |
| **In your project** | the exact files and functions in each project that use the lesson, marked **you** (you write it, in which stage) or **given** (ready-made in `starter/` - explained in the project's `07_guide/given_code.md`), and the theory chapter |
| 🎬 **Watch & explore** | real, checked videos (StatQuest, 3Blue1Brown, Computerphile …) with thumbnails, and interactive sites |
| 🎓 **For the defence** | the advanced material, folded away until you need it |
| `visualize.py` | the code that draws every picture — runnable, and part of the lesson: change a number, run again |

## Learning alone? Follow this route for every lesson

1. Read **In one sentence** and **the map**. Don't worry if it isn't clear yet.
2. Read **the story** and the **Words you need** table.
3. For each Part: read the idea, **watch the animation twice**, do the ✍️ calculation yourself on paper **before** reading
   the solution, then open the ✅ quick check.
4. Watch the first video in 🎬 *Watch & explore*.
5. Run the 🧪 worked example; then change one number and predict the new output before running it again.
6. Do *Try it yourself* — all the 🟢, then the 🟡. Leave the 🔴 for a second reading.
7. Read the 📝 summary. Can you explain each line to a friend without looking? If not, go back to that Part.
8. Only then open your project's stage in `04_build/`, the matching notebook in `02_examples/`, and build it in `starter/`.

The pictures use the **projects' real data and the students' own code**: Laith's SMS messages and tokenizer, Liraz's URLs
and `FeatureExtractor`, Seif's wines and network, Dani's football results, and Ryan's Olivetti faces and PCA (to redraw the
face pictures, run FaceID's `download_data.py` first). Only the optional extra lessons still use last year's material.

## The lessons

Every lesson below is used by at least one project this year: the **For** column says by whom, and each lesson ends
with "In your project" - the exact files and functions, marked *you* (you write it) or *given*.

| # | Lesson | For | The pictures that carry it |
|---|---|---|---|
| 00 | [The maths toolkit](00_math_toolkit/LESSON.md) | everyone, first | percentages, average, spread, probability, logs, slope, distance |
| | **Unit 1 — machine-learning foundations** | | |
| 01 | [What "learning" means: data, splits, overfitting](01_what_is_learning/LESSON.md) | everyone | overfitting animation, bias/variance dartboards |
| 02 | [Feature scaling](02_feature_scaling/LESSON.md) | Seif · Liraz · Kosai · Eran · Ryan · Laith | neighbours before/after, z-score animation, zig-zag gradient descent |
| 03 | [Confusion matrix, precision, recall, F1](03_confusion_matrix_metrics/LESSON.md) | everyone | the fishing net, threshold sweep, accuracy trap, macro-F1 |
| 04 | [The threshold, ROC and AUC](04_threshold_roc/LESSON.md) | Laith · Liraz · Eran · Kosai · Ryan | ROC drawn point by point, AUC as pairs, the two threshold rules |
| 05 | [Cross-validation, nested CV, leakage](05_cross_validation_leakage/LESSON.md) | everyone | k-fold animation, 89 % on pure noise, the duplicate trap |
| | **Unit 2 — text and search** | | |
| 06 | [Cleaning text](06_text_preprocessing/LESSON.md) | Laith · Liraz | three tokenizers on SMS words, special tokens, call vs call_later, a URL cut into parts |
| 07 | [TF-IDF](07_tfidf/LESSON.md) | Laith | the matrix built step by step, the IDF curve on 5,574 SMS, a real spam SMS weighed |
| 08 | [Distance, dot product and cosine](08_vectors_cosine/LESSON.md) | Ryan · Seif | wines as arrows, p = 1 / p = 2 / weights, nearest wines raw vs scaled, nearest faces by distance and by angle |
| | **Unit 3 — classic models** | | |
| 11 | [Naive Bayes from scratch](11_naive_bayes/LESSON.md) | Laith | Bayes as areas, a message classified word by word, log-odds |
| 12 | [Logistic regression and gradient descent](12_logistic_regression/LESSON.md) | Liraz · Laith · Eran · Kosai · Dani | sigmoid, log-loss, a boundary learning on real URLs |
| 13 | [Decision trees and random forests](13_trees_forests/LESSON.md) | Liraz | Gini, a tree overfitting, a forest voting, importance |
| 14 | [SVM and calibration](14_svm_calibration/LESSON.md) | Dani | the widest street, the C sweep, Platt scaling |
| 15 | [k-nearest neighbours](15_knn/LESSON.md) | Seif · Ryan | the neighbourhood growing on real wines, k regions, alpha |
| 16 | [The kd-tree and the curse of dimensionality](16_kdtree/LESSON.md) | Seif | building cut by cut, search with pruning, 2 % → 59 % |
| 17 | [Learning feature weights](17_feature_weights/LESSON.md) | Seif · Kosai · Eran · Laith · Liraz | the staircase score, coordinate search live, the incremental update |
| 18 | [URL features and entropy](18_url_features_entropy/LESSON.md) | Liraz | URL anatomy, entropy string by string, train/serve skew |
| | **Unit 4 — deep learning and vision** | | |
| 19 | [Images as numbers](19_images_as_numbers/LESSON.md) | Ryan | zoom into pixels, BGR, equalisation, normalisation |
| 20 | [Neurons, layers, softmax](20_neurons_softmax/LESSON.md) | Ryan · Dani · Seif · Eran · Kosai | a neuron with numbers, a forward pass, softmax training |
| 21 | [Backprop, optimisers, the schedule](21_backprop_optimizers/LESSON.md) | Kosai · Eran · Seif · Ryan · Dani | backprop step by step, learning rates, SGD vs Adam |
| 24 | [Training in practice](24_training_in_practice/LESSON.md) | everyone | augmentation, class weights, label smoothing, early stopping |
| 25 | [Face detection: Haar and the cascade](25_face_detection_haar/LESSON.md) | Ryan | Haar features, the integral image, sliding windows |
| | **Unit 5 — systems and business algorithms** | | |
| 31 | [TCP streams and framing](31_tcp_framing/LESSON.md) | everyone | glued and cut messages, a live socket demo |
| 32 | [Threads, races, locks](32_threads_locks/LESSON.md) | everyone | the race step by step, a measured race, deadlock |
| 33 | [Databases: constraints, transactions, indexes](33_databases/LESSON.md) | everyone | real IntegrityErrors, rollback, the index measured |
| | **Unit 6 — new this year** | | |
| 34 | [PCA and eigenfaces](34_pca_eigenfaces/LESSON.md) | Ryan | the turning line, power iteration converging, the Gram trick measured, faces rebuilt |
| 35 | [Elo ratings](35_elo_ratings/LESSON.md) | Dani | the expected-score curve, one update, 150 years of ratings, the choice of K |
| 36 | [Monte Carlo simulation](36_monte_carlo/LESSON.md) | Dani | darts for π, drawing an outcome, the √n funnel, the 2022 World Cup |
| 37 | [Fairness by group](37_fairness_by_group/LESSON.md) | Kosai · Dani | one line for two groups, the gap at the same share called, small-group error bars |
| 38 | [Passwords, keys and TLS](38_passwords_keys_tls/LESSON.md) | everyone | hash speeds measured, the salt, the lock, random keys, the TLS handshake |


## Optional extra lessons

Nine lessons written for last year's projects (search engines, a deep emotion network, hotel booking, a
language game). No project uses them this year; they are kept in [`extra/`](extra/README.md) as optional reading - good
background for the "why didn't you use ...?" questions at the defence.

| # | Lesson | The pictures that carry it |
|---|---|---|
| 09 | [BM25 and the inverted index](extra/09_bm25_inverted_index/LESSON.md) | saturation (k1 sweep), the b knob, the index walk, the b = 0 experiment |
| 10 | [P@k and MRR](extra/10_ranking_metrics/LESSON.md) | walking down a ranking, TF-IDF vs BM25 on the real data |
| 22 | [Convolution and pooling](extra/22_convolution_pooling/LESSON.md) | a filter sliding with numbers, real filters, receptive field |
| 23 | [ResNet, BatchNorm, Dropout](extra/23_resnet_batchnorm/LESSON.md) | EmotionNet's shapes, the residual block, vanishing gradients |
| 26 | [Real time and smoothing](extra/26_realtime_smoothing/LESSON.md) | the frame budget, flicker vs smoothed, the delay |
| 27 | [Interval overlap](extra/27_intervals_overlap/LESSON.md) | nights not days, all eight cases, the De Morgan proof |
| 28 | [Room allocation strategies](extra/28_allocation_strategies/LESSON.md) | a month filling up, the 200-month experiment |
| 29 | [The pricing rule chain](extra/29_rule_chain_pricing/LESSON.md) | the invoice waterfall, the chain, the wrong order |
| 30 | [State machines (+ LanGame scoring)](extra/30_state_machines/LESSON.md) | both FSMs animated, the transition table, scoring |

## The order for each student

Teach the lesson **before** the student starts that stage (`NN_Project/04_build/`). The same list is in each `START_HERE.md`.

| Student | Project | Lessons, in order (→ stage of the build guide) |
|---|---|---|
| Kosai | [CreditDefault](../03_CreditDefault/START_HERE.md) | 01, 05 (st. 1) → 02 (st. 2) → 12, 21 (st. 3) → 03, 04, 24 (st. 4) → 20, 17, 37 (st. 5) → 33, 38 (st. 6a) → 31, 32 (st. 6b) |
| Eran | [HotelCancel](../06_HotelCancel/START_HERE.md) | 00 (st. 1) → 05 (st. 1-2) → 02 (st. 2) → 12 (st. 3) → 03 (st. 3) → 20, 21, 24 (st. 4) → 04, 17 (st. 5) → 31, 32, 33, 38 (st. 6a, 6b) |
| Dani | [MatchPredict](../09_MatchPredict/START_HERE.md) | 01, 05 (st. 1) → 12, 35 (st. 2) → 20, 21, 24 (st. 3) → 03, 14, 37 (st. 4) → 36 (st. 5) → 33, 38 (st. 6a) → 31, 32 (st. 6b) |
| Laith | [SpamClassifier](../10_SpamClassifier/START_HERE.md) | 00 (st. 1) → 05 (st. 1) → 06 (st. 2) → 07, 02 (st. 3) → 11, 17 (st. 4) → 12, 03, 24 (st. 5) → 04 (st. 6) → 33, 31, 32, 38 (st. 7a, 7b) |
| Liraz | [PhishGuard](../12_PhishGuard/START_HERE.md) | 18 (st. 1) → 05 (st. 2) → 02 (st. 3) → 00, 12 (st. 4) → 24, 13, 03 (st. 5) → 04, 17 (st. 6) → 33, 31, 32, 38 (st. 7a, 7b) |
| Seif | [WineGrader](../13_WineGrader/START_HERE.md) | 33, 01 (st. 1, 2) → 02, 08 (st. 3) → 15, 03, 05 (st. 4) → 16 (st. 5) → 17 (st. 6) → 20, 21, 24 (st. 6b) → 31, 32, 38 (st. 7b) |
| Ryan | [FaceID](../14_FaceID/START_HERE.md) | 19, 05 (st. 1) → 00, 34 (st. 2) → 20, 21, 24 (st. 3) → 04, 03, 15 (st. 4) → 25 (st. 5) → 33, 31, 32, 38 (st. 6a, 6b) |

Start every student with Lesson 00 (or the sections of it their lessons point to). Lessons 01, 02, 03, 04, 05, 12, 17, 20, 21, 24, 31, 32, 33 and 38 are shared by four or more students — teach them to the whole group together.

## How to teach a lesson (a 45-minute plan that works for all of them)

1. **Story (3 min)** — tell the lesson's story; ask the class how *they* would solve it before any algorithm.
2. **Predict (2 min)** — before playing the animation, students guess on paper what will happen.
3. **Watch (10 min)** — play the GIF / MP4; pause at each step and let a student say the numbers aloud.
4. **By hand (10 min)** — the worked example on the board, then a second one in pairs (in *Activities*).
5. **Unplugged (10 min)** — one activity from the lesson: students *are* the algorithm.
6. **Misconceptions (5 min)** — read the table; ask who believed which one.
7. **Exit ticket (5 min)** — one *Check yourself* question on paper; the answers tell you what to repeat.

Homework: the matching notebook in `NN_Project/02_examples/` and exercises in `03_exercises/`, then the stage in `04_build/`.

## Running the pictures yourself

```bash
pip install -r requirements.txt           # numpy, matplotlib, scikit-learn, nltk ... (+ ffmpeg for the MP4s)
cd lessons/15_knn
python visualize.py                       # redraw this lesson's figs/ and videos/
python visualize.py --live                # the interactive version with a slider (lessons 01, 02, 03, 04, 09, 15)
python visualize.py --only knn_query      # just one picture
```

Live demos that run real code in class: `31_tcp_framing/demo_socket.py` (TCP gluing and cutting messages) and
`32_threads_locks/race_demo.py` (a real race condition, then the lock).

**For the teacher — rebuilding everything:** `python tools/build_lessons.py` redraws every lesson and rebuilds
`LESSONS.html` (needs pandoc; `--no-video` skips the MP4s, `--html-only` only rebuilds the HTML). Edit a lesson's
`LESSON.md` or `visualize.py`, never the generated files. Shared drawing code (colours, the drawn faces, the PhishGuard
features) is in `_viz/common.py`.
