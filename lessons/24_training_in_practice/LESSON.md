# Lesson 24 — Training in practice: augmentation, class weights, label smoothing, early stopping

> **For:** Eran (HotelCancel stage 4) · Kosai (CreditDefault stage 4) · Liraz (PhishGuard stage 5) · Seif (WineGrader stage 6b) · Ryan (FaceID stage 3) · Dani (MatchPredict stage 3) · Laith (SpamClassifier stage 5) &nbsp;·&nbsp; **Time:** 2 × 45 min
> **Before:** Lessons 01, 21 &nbsp;·&nbsp; **After this:** the evaluation chapter (Lesson 03 for 3 grades)

**In one sentence:** four standard tricks — make mistakes on a rare class cost more, keep the best epoch, don't demand
100 % certainty, and (for pictures) change the training examples a little every time — turn a model that memorises into
one that generalises.

## 🗺️ The map of this lesson

```mermaid
flowchart LR
    P1["problem: memorises"] --> F1["1 · augmentation"]
    P2["problem: ignores the rare<br/>'high' wines"] --> F2["2 · class weights"]
    P3["problem: wrong labels,<br/>over-confidence"] --> F3["3 · label smoothing"]
    P4["problem: when to stop?"] --> F4["4 · early stopping<br/>+ checkpoint"]
```

## The story

> Seif trains the wine network (Lesson 20). Three problems show up, one after the other:
>
> 1. After many epochs the network is much better on the training wines than on new ones — it **memorised**.
> 2. It rarely says "high": only 1,009 of 5,320 wines are high, so ignoring them is the cheapest strategy.
> 3. The grades come from human tasters, who disagree — some labels are simply **wrong**, and the network tries hard to be
>    100 % sure about them anyway.
>
> Each problem has a standard fix. This lesson explains four tricks — with the numbers. Which projects use which:
>
> | trick | used this year by |
> |---|---|
> | 1 · augmentation | nobody — it is for models that learn from pictures; for Ryan it is a good defence question ("why not?") |
> | 2 · class weights | Seif (in the network); Kosai measured them and decided against |
> | 3 · label smoothing | nobody — a defence question ("why not?") |
> | 4 · early stopping and checkpoints | everyone who trains with epochs: Kosai, Eran, Liraz, Seif, Ryan, Dani |

### 🌍 Real world

* **Self-driving car companies** augment their camera pictures with fake rain, fog, darkness and glare, so the car has "seen"
  bad weather it was never driven in.
* **Medical image models** have few pictures of rare diseases — they use class weights (or show rare cases more often), the
  same fix as Seif's "high" wines.
* **A student revising**: practising the same 20 questions until you memorise them is overfitting; practising with the
  numbers changed every time is augmentation. Stopping when your practice-exam grade stops improving is early stopping.

## Words you need

| word | meaning |
|---|---|
| **augmentation** | small random changes to each training picture every epoch (flip, rotate, crop, erase) |
| **imbalanced classes** | some answers are much rarer than others |
| **class weight** | a multiplier on the loss: mistakes on rare classes cost more |
| **label smoothing** | the target is "91 % right answer, a little for each other", not "100 %" |
| **training curve** | a chart of the loss / accuracy after every epoch |
| **early stopping** | stop training when the validation score hasn't improved for a while |
| **patience** | how many epochs to wait for an improvement (Laith: 5; Eran: 8; Kosai, Seif, Liraz: 10; Ryan: 30; Dani: 50) |
| **checkpoint** | a saved copy of the weights — the best ones so far |

---

## 1. Augmentation — more data for free (pictures only)

*No project uses it this year. Ryan is the one who could: he has only 6 training photos per person, and "why didn't you
augment?" is a good defence question. (His answer: PCA + softmax is fast and already reaches 0.938; augmentation is the
first idea for "future work".)*

![augmentation](figs/augmentation.png)

Every epoch, before a face enters the model, it is changed a little at random:

| change | why it's allowed |
|---|---|
| horizontal flip | a face is still the same person in the mirror |
| rotation up to 10° | people tilt their heads |
| a small crop | the face detector isn't perfectly centred |
| erase a small rectangle | a hand, glasses, hair in front of the face |

Watch one stored face over 16 epochs — the model gets a slightly different picture every time:

![augmentation, live](figs/augment_live.gif)

The model never sees the exact same picture twice, so memorising becomes hard → typically a few % better on new faces.

⚠️ **Training only.** The validation, test and camera pictures are never changed — otherwise scores change on every run, and
the camera would see "random" faces. A project with augmentation keeps two separate preparations: one for training, one
for everything else.

## 2. Imbalance — class weights

![class weights](figs/class_weights.png)

$$\text{weight}_i = \frac{\text{total wines}}{K \times \text{wines of class } i}\qquad K = 3\text{ grades}$$

Seif's 5,320 wines (after removing the copies, Lesson 05):

```
low:     5,320 / (3 × 1,988) = 5,320 / 5,964 = 0.89
medium:  5,320 / (3 × 2,323) = 5,320 / 6,969 = 0.76      the commonest: a mistake is cheapest
high:    5,320 / (3 × 1,009) = 5,320 / 3,027 = 1.76      the rarest: a mistake costs 2.3× more than on medium
```

Why this formula? If every class had the same number of wines (5,320 / 3 = 1,773 each), every weight would be exactly 1.
Rare classes get more than 1, common ones less. The weights go into the loss: each wine's −ln p is multiplied by its
grade's weight (Seif: `class_weights` and `weighted_ce` in `ml/netfit.py`). Now ignoring "high" is expensive, and the
network starts trying. (The same problem as Seif's alpha in k-NN, Lesson 15.)

**Two classes — Kosai's test.** Only 22 % of Kosai's customers default, so each defaulter could count 3.58× in the loss
(payers ÷ defaulters). Kosai measured it: AUC +0.003 and 1 % less cost — but the average risk shown doubled (0.22 → 0.44),
so an agent would read "risk 53 %" for a customer whose real chance is lower. So Kosai trains **without** class weights and lets
the **threshold** (Lesson 04) do the balancing. Both decisions are right — because each was measured.

### What class weights really do — measured

Seif's own network (`NeuralNetClassifier`: 32 hidden neurons, dropout 0.2, z-scored wines) trained twice on the same 4,255
wines — with and without class weights — and tested on the same 1,065 (the average of 3 runs):

![per-class results](figs/per_class_real.png)

Look at **high**: with the weights, recall rises from 0.49 to **0.72** — the network now finds most high wines. The price:
its precision falls (0.60 → 0.44: more wines it *calls* high aren't), medium recall falls, and accuracy drops from 0.61 to
0.56. Neither version is "the right one" — it depends on what a mistake costs the sommelier. This chart is exactly what to
look at: **per-class precision and recall**, never just accuracy (Lesson 03).

## 3. Label smoothing — don't demand 100 % certainty

*No project uses it this year. Seif's tasters' grades are a good example of the problem it solves.*

![label smoothing](figs/label_smoothing.png)

$$y_i = (1 - \varepsilon)\times\text{onehot}_i + \frac{\varepsilon}{K}\qquad \varepsilon = 0.1$$

**Step by step (Seif's 3 grades, truth = high):**

```
normal target ("onehot"):   [0, 0, 1]                  100 % high
(1 − ε) × onehot:           [0, 0, 0.9]
ε / K = 0.1 / 3 = 0.033    → add to every position:
smoothed target:            [0.033, 0.033, 0.933]      (adds up to 1)
```

The loss becomes Σ yᵢ × (−ln pᵢ) — a bit of loss for every class. The right panel: with the normal target the loss is lowest
at 100 % (it never stops pushing); with smoothing the loss is lowest at about **93 %**. The network stops chasing certainty on
labels that may be wrong, and its shown confidence ("81 % high") becomes more honest.

## 4. When to stop — early stopping and checkpoints

![early stopping](figs/early_stopping.gif)

*(Illustration.)* After every epoch, measure the score on the **validation** part:

```
new best?  → keep a copy of the weights, remember this epoch
no?        → if (this epoch − the best epoch) reaches the patience → stop
```

Here the best epoch is 22, training stops at 30, and the model keeps **epoch 22** — never the over-trained end. Eran's
version (`ml/callbacks.py`), the same idea in every project:

```python
def on_epoch_end(self, trainer, epoch, logs):
    if logs[self.monitor] > self.best:                 # a new best validation AUC
        self.best, self.best_epoch = logs[self.monitor], epoch
        self.best_params = trainer.model.get_params()  # keep a copy of the weights
    elif epoch - self.best_epoch >= self.patience:
        trainer.stop = True

def restore(self, model):                              # after training: back to the best epoch
    model.set_params(self.best_params)
```

Liraz adds one more helper, **ReduceLR**: after 5 epochs without a better validation F1 it halves the learning rate —
smaller steps near the bottom of the valley (Lesson 21) — and early stopping ends the run after 10.

The saved bundle also stores the preparation numbers (the scaler, the encoder, the average face), so a model file can
never be used with the wrong preparation (Lesson 19).

## 5. Reading training curves

| you see | it means | do |
|---|---|---|
| both losses fall together | still learning | continue |
| training ↓, validation ↑ | overfitting | the checkpoint keeps the best; more data, a stronger brake, dropout (Seif's network has it) |
| both flat and high | not learning: lr too small, or a bug | check lr; check labels match pictures |
| loss = `nan` | lr too high, or ln(0) | lower lr |
| loss stuck at ln K (Seif: ln 3 = 1.10; Ryan: ln 40 = 3.69) | the model guesses uniformly | a pipeline bug |

## 🧪 Worked example: the numbers of Parts 2–4 in Python

```python
import numpy as np

counts = {"low": 1988, "medium": 2323, "high": 1009}              # Seif's wines without the copies
total, K = sum(counts.values()), len(counts)
weights = {g: round(total / (K * n), 2) for g, n in counts.items()}
print(weights)              # {'low': 0.89, 'medium': 0.76, 'high': 1.76}

eps = 0.1
onehot = np.array([0, 0, 1], float)                             # truth = high
smooth = (1 - eps) * onehot + eps / K
print(smooth.round(3), smooth.sum())                            # 0.033 0.033 0.933, sum 1

val_acc = [0.50, 0.55, 0.58, 0.60, 0.61, 0.60, 0.61, 0.60, 0.59, 0.61, 0.60, 0.60, 0.59]
best, best_epoch, bad, patience = 0, 0, 0, 3
for epoch, acc in enumerate(val_acc, start=1):
    if acc > best:
        best, best_epoch, bad = acc, epoch, 0                   # save the checkpoint here
    else:
        bad += 1
        if bad >= patience:
            print(f"stop after epoch {epoch}; the checkpoint holds epoch {best_epoch} ({best})")
            break
```

## 6. Common mistakes

| student says | the truth |
|---|---|
| "Augment the test set too" | Then you measure on pictures that don't exist. |
| "Early stopping wastes the last epochs" | Those epochs made it worse; the checkpoint keeps the best. |
| "Class weights make everything better" | They trade a bit of accuracy on common classes for recall on rare ones. Report per-class F1. |
| "Upside-down faces are good augmentation" | Only changes the camera could really produce. A webcam never sees you upside down. |

## 📝 Summary

> * **Class weights** = total ÷ (K × count): rare classes cost more (Seif's high wines 1.76, medium 0.76). Measured: high
>   recall 0.49 → 0.72, accuracy 0.61 → 0.56. Check per-class precision and recall.
> * **Early stopping**: keep the best validation epoch (checkpoint), stop after `patience` epochs without improvement.
> * **Label smoothing** ε = 0.1: target 0.933 / 0.033 for 3 grades — no chasing 100 % on possibly wrong labels.
> * **Augmentation**: random flips, small rotations, crops, erasing — training pictures only.
> * Read the **curves**: training ↓ validation ↑ = overfitting; stuck at ln K (Seif: ln 3 = 1.10) = a bug.

## 7. Activities

1. **Augment by hand (5 min).** Hold a printed face mirrored, tilted, half-covered: still the same person? Which change is
   *not* allowed? (Upside down — webcams don't see that.)
2. **Weights (10 min).** Compute Laith's two class weights: 4,827 ham and 747 spam. (5,574 / (2 × 4,827) = 0.58 and
   5,574 / (2 × 747) = 3.73.) Then Seif's three.
3. **Be the early-stopping helper (10 min).** Read 20 validation accuracies aloud; students track "best" and "patience" and
   shout STOP.

## 8. Do it yourself

<details><summary>1. Seif has 1,988 low wines of 5,320. Their class weight?</summary>

5,320 / (3 × 1,988) = 5,320 / 5,964 = **0.89**.
</details>

<details><summary>2. With ε = 0.2 and K = 4, the smoothed target for the true class and for the others?</summary>

others 0.2 / 4 = **0.05** · true class 0.8 + 0.05 = **0.85** (check: 0.85 + 3 × 0.05 = 1).
</details>

<details><summary>3. Validation: 0.60, 0.62, 0.61, 0.63, then 8 epochs below 0.63. Which epoch is saved, and when does training stop?</summary>

Epoch 4 (0.63) is saved; training stops after epoch 12.
</details>

## 9. In your project

| Project | Where |
|---|---|
| [HotelCancel](../../06_HotelCancel/START_HERE.md) | `ml/callbacks.py` → `EarlyStopping.on_epoch_end` (you, stage 4), `EarlyStopping.restore` (you, stage 4) · `ml/trainer.py` → `Trainer.fit` (you, stage 3) · theory [`05_network`](../../06_HotelCancel/01_theory/05_network.md) |
| [CreditDefault](../../03_CreditDefault/START_HERE.md) | `ml/callbacks.py` → `EarlyStopping.restore` (given) · `ml/tuning.py` → `grid_network` (given) · theory [`05_network`](../../03_CreditDefault/01_theory/05_network.md) · given code explained: [`given_code`](../../03_CreditDefault/07_guide/given_code.md) |
| [PhishGuard](../../12_PhishGuard/START_HERE.md) | `phishguard/ml/callbacks.py` → `ReduceLR` (you, stage 5 - in part), `Checkpoint` (you, stage 5 - in part) · theory [`05_callbacks_tuning_forest`](../../12_PhishGuard/01_theory/05_callbacks_tuning_forest.md) |
| [WineGrader](../../13_WineGrader/START_HERE.md) | `ml/netfit.py` → `class_weights` (you, stage 6b), `train_net` (given) · theory [`07_softmax_and_network`](../../13_WineGrader/01_theory/07_softmax_and_network.md) · given code explained: [`given_code`](../../13_WineGrader/07_guide/given_code.md) |
| [FaceID](../../14_FaceID/START_HERE.md) | `ml/trainer.py` → `Trainer.fit` (you, stage 3) · `ml/tuning.py` → `grid_search` (you, stage 4) · theory [`05_training_callbacks_tuning`](../../14_FaceID/01_theory/05_training_callbacks_tuning.md) |
| [MatchPredict](../../09_MatchPredict/START_HERE.md) | `ml/callbacks.py` → `EarlyStopping.restore` (given) · `ml/tuning.py` → `grid_lr` (given) · theory [`05_tuning`](../../09_MatchPredict/01_theory/05_tuning.md) · given code explained: [`given_code`](../../09_MatchPredict/07_guide/given_code.md) |
| [SpamClassifier](../../10_SpamClassifier/START_HERE.md) | `model/callbacks.py` → `EarlyStopping` (you, stage 5 - in part), `Checkpoint` (you, stage 5 - in part) · theory [`05_logistic`](../../10_SpamClassifier/01_theory/05_logistic.md) |

**you** = you write it in that stage of `04_build/` · **given** = it comes ready-made in `starter/`, and you
must still be able to explain it. To see it working, follow your project's `07_guide/run_it.md`.

## 🎬 Watch & explore

| | |
|---|---|
| <a href="https://www.youtube.com/watch?v=rfM4DaLTkMs"><img src="https://img.youtube.com/vi/rfM4DaLTkMs/mqdefault.jpg" width="240" alt="video"></a> | **deeplizard — Data augmentation explained**. Part 1. |
| <a href="https://www.youtube.com/watch?v=yY1Qh_4LHf8"><img src="https://img.youtube.com/vi/yY1Qh_4LHf8/mqdefault.jpg" width="240" alt="video"></a> | **Data augmentation explained simply**. A second, short explanation. |

**Read more:**
* Andrej Karpathy — [A Recipe for Training Neural Networks](https://karpathy.github.io/2019/04/25/recipe/)
