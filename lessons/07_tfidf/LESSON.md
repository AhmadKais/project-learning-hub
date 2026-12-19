# Lesson 07 — TF-IDF: turning text into numbers that mean something

> **For:** Laith (SpamClassifier stage 3) &nbsp;·&nbsp; **Time:** 2 × 45 min
> **Before:** Lesson 00 §7 (logarithms), §10 (distance); Lesson 06 &nbsp;·&nbsp; **After this:** Lessons 11, 12

**In one sentence:** a word is important for a message if it is **frequent in it** and **rare in the others** — TF-IDF is
that sentence turned into arithmetic.

## 🗺️ The map of this lesson

```mermaid
flowchart LR
    A["clean tokens<br/>(Lesson 06)"] --> B["1 · Count:<br/>bag of words"]
    B --> C["2 · TF:<br/>share of this SMS"]
    C --> D["3 · DF & IDF:<br/>how rare elsewhere"]
    D --> E["4 · TF × IDF"]
    E --> F["5 · L2:<br/>same length"]
    F --> G["a row of numbers<br/>per message"]
```

## The story

> Laith now has clean token lists for 5,574 SMS (Lesson 06). His models (Lessons 11, 12) need **numbers**, one row per
> message. Counting tokens is the obvious answer — but "call" is in 552 messages, spam and ham alike, while "prize" is in
> only 84, nearly all spam. A plain count gives both the same weight. He wants the tokens that make a message
> **different** to weigh more.

## Words you need

| word | simple meaning | in Laith's project |
|---|---|---|
| **document** | one text | one SMS |
| **collection** (corpus) | all the documents | the training SMS |
| **token** | one cleaned word or word pair (Lesson 06) | `prize`, `call_later` |
| **TF** — term frequency | how much of **this** message the token is | "free" 2 of 4 tokens → 0.5 |
| **DF** — document frequency | in how many **messages** the token appears (each message counts once) | "free" in 229 SMS |
| **N** | the number of training messages | 5,574 (all) |
| **IDF** — inverse document frequency | a weight: big for rare tokens, small for common ones | |
| **TF-IDF** | TF × IDF — the final weight | |
| **vector** | the row of numbers describing one message (Lesson 00 §10) | |
| **L2 normalisation** | dividing a vector by its length so its length becomes 1 | |

---

## Part 1 — Bag of words: just count

> 📖 Laith starts simple. Three tiny SMS (already cleaned, without the pairs):

```
SMS 1:  free free prize call       (spam)
SMS 2:  call later sorry           (ham)
SMS 3:  free lunch call            (ham)
```

Make a table: one **row per SMS**, one **column per token**, and in each cell **how many times** the token appears.

![bag of words](figs/bag_of_words.png)

That's a **bag of words**: pour the words into a bag and count them — the order is forgotten ("dog bites man" = "man bites
dog"). Each SMS is now a row of numbers, which a computer can compare.

**The problem:** `call` is in **every** SMS. It describes *none* of them better than the others. We want it to weigh **less**.

### 🧠 An everyday picture

At a party you're told *"find Dana — she's wearing jeans"*. Useless: everyone is wearing jeans. *"She's wearing a red hat"*
— now you find her at once. A word in every message is "jeans"; a rare word is "the red hat". **IDF measures how much of a
red hat a word is.**

## Part 2 — TF-IDF, step by step (Laith's formula)

![TF-IDF step by step](figs/tfidf_build.gif)

### Step 1 — TF: the share of this message

`free` is 2 of the 4 tokens of SMS 1 → TF = 2 ÷ 4 = **0.5**. `prize` and `call`: 1 ÷ 4 = 0.25.

Why divide by the length? An SMS can be 3 tokens or 30. "free" once in a 3-token SMS is a much stronger signal than "free"
once in a 30-token SMS.

### Step 2 — DF: in how many messages?

Count each **message** once, no matter how many times the token appears in it:

```
free:   SMS 1, SMS 3           → DF = 2
call:   SMS 1, SMS 2, SMS 3    → DF = 3
prize:  SMS 1                  → DF = 1     (later, sorry, lunch: also 1)
```

### Step 3 — IDF: rare → big weight

Laith's formula (N = 3 messages):

$$\text{idf} = \ln\frac{N}{1+\text{DF}} + 1$$

Read it in three parts:

1. **N ÷ (1 + DF)** — "one in how many messages has this token?" Rare token → big number. The `1 +` avoids dividing by zero.
2. **ln( … )** — shrink it so it grows slowly (Lesson 00 §7). Without the log, a token in 1 of 5,574 SMS would weigh
   thousands of times more than a common one — far too much.
3. **+ 1** — so a common token is **weakened, not deleted**.

```
prize:  3 ÷ (1 + 1) = 1.5      ln(1.5)  =  0.4055    + 1  →  idf = 1.4055
free:   3 ÷ (1 + 2) = 1        ln(1)    =  0         + 1  →  idf = 1.0000
call:   3 ÷ (1 + 3) = 0.75     ln(0.75) = −0.2877    + 1  →  idf = 0.7123
```

(`ln` on the calculator, or `math.log(...)` in Python.) `call`, in every message, ends up **below 1**: with only 3 messages
the `1 +` matters a lot. With Laith's 5,574 messages it hardly does.

### The IDF curve on the real SMS

![idf curve](figs/idf_curve.png)

On all 5,574 SMS: "ringtone" (in 29) gets 6.22, "prize" (84) 5.18, "free" (229) 4.19, "call" (552) 3.31. The curve drops
fast and then flattens — that's the log.

### Step 4 — TF × IDF

```
SMS 1:   free 0.5 × 1.0 = 0.500     prize 0.25 × 1.4055 = 0.351     call 0.25 × 0.7123 = 0.178
```

Read it: *"`prize` describes SMS 1 better than `call`, even though each appears once — because prize is rare."*

Multiplying means a token needs **both** to weigh a lot:

![TF × IDF as a map](figs/tf_idf_map.png)

The words of one real spam SMS, *"Win a £1000 cash prize or a prize worth £5000"*: `moneytoken` is 2 of its 7 words but is
in 400 SMS — medium. `worth` is rarer but there once — medium. `prize` is **both** (2×, and in only 84 SMS) — the heaviest.

### Step 5 — L2 normalisation: make every row the same length

> 📖 After Step 4 the rows still have different lengths: a message made of rare tokens gets big numbers, a message of common
> tokens small ones. Laith's model would partly learn "how rare are the words" instead of "which words, in what mix".

The **length** of a row of numbers is Pythagoras (Lesson 00 §10): the root of the sum of the squares. Divide every number by
the length and every row has length 1:

```
length of SMS 1 = √(0.500² + 0.351² + 0.178²) = √(0.250 + 0.123 + 0.032) = √0.405 = 0.636
divide every number by 0.636:   free 0.500 ÷ 0.636 = 0.79    prize 0.55    call 0.28
check: √(0.79² + 0.55² + 0.28²) = √(0.62 + 0.30 + 0.08) = √1.00 ✓
```

Watch it on arrows (only two tokens, so we can draw it). Three SMS with different lengths — after dividing, all three end on
the same circle, each still **pointing** its own way:

![L2 normalisation on arrows](figs/l2_arrows.gif)

After normalising, only the **proportions** remain — which tokens, in what mix — not how big the numbers were.

![final matrix](figs/tfidf_final.png)

## Part 3 — On Laith's real SMS

![the heaviest words in spam and ham](figs/spam_ham_words.png)

Each class has its own "fingerprint": ham is "i'm, come, get, good, sorry, home"; spam is the special tokens of Lesson 06
(`phonetoken`, `moneytoken`), then "call, free, txt, claim, prize". "call" is heavy in **both** — the pairs of Lesson 06 help.
TF-IDF has turned 5,574 messages into numbers in which this difference is visible — and that's what Laith's models (Lessons
11, 12) learn from.

### 🌍 Real world

* **Early search engines** (and library catalogues) ranked pages with TF-IDF: a page that mentions "marathon" 20 times beats
  one that mentions it once.
* **News sites** pick an article's keywords/tags with TF-IDF: the words frequent in this article and rare in others.
* **Plagiarism checkers** compare TF-IDF rows of two essays: two rows pointing the same way = suspiciously similar.
* **Hashtags** work like IDF in reverse: #love is on millions of posts (useless for finding anything); #TelAvivMarathon2026
  is rare and precise.

## Part 4 — The bug everyone makes once

```python
df = Counter()
for tokens in messages:
    df.update(set(tokens))      # set() !  — each token counts ONCE per message
```

![the set() bug](figs/df_bug.png)

Without `set()`, a spam e-mail that shouts "free" 500 times gives "free" a DF of 501 — it looks like the commonest word in
the world, gets a tiny IDF, and the spam signal disappears. Laith's `FeatureEngineer.fit` counts
`set(tokens)` for each message; Laith's tests `test_vocab_comes_from_train_only` and `test_idf_rare_word_counts_more`
guard the vocabulary and the IDF.

## Part 5 — ⚠️ Other books use other formulas

| where | TF | IDF | check values |
|---|---|---|---|
| **Laith's project** | count ÷ number of tokens in the message | `ln(N / (1 + df)) + 1` | N = 1000: df 1000 ≈ 1.0, df 100 ≈ 3.3, df 5 ≈ 6.1 |
| scikit-learn's `TfidfVectorizer` | raw count | `ln((1 + N) / (1 + df)) + 1` | N = 3: df 2 → 1.2877, df 1 → 1.6931, df 3 → 1.0000 |

Laith's df = 100, step by step: N ÷ (1 + df) = 1000 ÷ 101 = 9.90 → ln(9.90) = 2.29 → + 1 = **3.29**.

All of them follow the same idea; the small differences only move the numbers a little. **Use your own project's formula
exactly** — the tests check the numbers. And at the defence: "why didn't you use scikit-learn?" — because writing it yourself
is the point of the project, and you can explain every number.

Laith keeps only the most common tokens (`vocab_size` in `config.yaml`: **2,000**, chosen by `tune.py`): a token seen in
one message is mostly noise, and fewer columns keep the model small.

## Part 6 — Fit once, reuse forever

IDF is **learned** from the training messages — like the average and std of Lesson 02. A new SMS is turned into numbers with
the **saved** vocabulary and IDF:

```mermaid
flowchart LR
    T["training SMS"] -->|"fit: vocabulary,<br/>DF, IDF"| S[("vectorizer.json<br/>in the bundle")]
    S -->|transform| A["training rows"]
    S -->|transform| B["a NEW SMS<br/>(unknown tokens are ignored)"]
```

A token the training messages never contained has no column — it's simply ignored. And computing IDF with the test messages
included is leakage (Lesson 05).

---

## 🧪 Worked example: the three SMS in Python

```python
import math
from collections import Counter

docs = [["free", "free", "prize", "call"],
        ["call", "later", "sorry"],
        ["free", "lunch", "call"]]
N = len(docs)

df = Counter()
for d in docs:
    df.update(set(d))                                       # each message once

idf = {t: math.log(N / (1 + c)) + 1 for t, c in df.items()}

def tfidf(doc):
    row = {t: c / len(doc) * idf[t] for t, c in Counter(doc).items()}    # TF × IDF
    length = math.sqrt(sum(v * v for v in row.values()))
    return {t: round(v / length, 2) for t, v in row.items()}           # L2

print(round(idf["prize"], 4), round(idf["free"], 4), round(idf["call"], 4))   # 1.4055 1.0 0.7123
print(tfidf(docs[0]))      # {'free': 0.79, 'prize': 0.55, 'call': 0.28}
```

## Try it yourself

<details><summary>1. 🟢 Bag of words for "spam spam eggs" and "eggs ham". Columns: eggs, ham, spam.</summary>

Row 1: eggs 1, ham 0, spam 2. Row 2: eggs 1, ham 1, spam 0.
</details>

<details><summary>2. 🟢 4 messages. "free" appears 3 times in message 1 and once in message 3. DF?</summary>

**2** — it's in two messages. The 3 times inside message 1 don't matter for DF.
</details>

<details><summary>3. 🟡 N = 5 SMS, "prize" in 1 of them. Laith's IDF, every step.</summary>

5 ÷ (1 + 1) = 2.5 → ln(2.5) = 0.9163 → + 1 = **1.9163**.
</details>

<details><summary>4. 🟡 SMS 3 = "free lunch call". Its TF-IDF row and normalised row.</summary>

TF: each 1 ÷ 3 = 0.333. free 0.333 × 1.0 = 0.333 · lunch 0.333 × 1.4055 = 0.469 · call 0.333 × 0.7123 = 0.237 ·
length √(0.111 + 0.220 + 0.056) = √0.387 = 0.622 → **0.54, 0.75, 0.38**.
</details>

<details><summary>5. 🟡 Normalise the row (3, 4). Then (30, 40).</summary>

length √(9 + 16) = 5 → **(0.6, 0.8)**. (30, 40) has length 50 → also **(0.6, 0.8)** — the same proportions.
</details>

<details><summary>6. 🟡 Laith's formula, N = 1000, "ringtone" in 5 messages. IDF?</summary>

1000 ÷ (1 + 5) = 166.7 → ln(166.7) = 5.12 → + 1 = **6.12**.
</details>

<details><summary>7. 🔴 A token is in every training SMS. Laith's IDF with N = 1000, df = 1000? What's strange?</summary>

1000 ÷ 1001 = 0.999 → ln = −0.001 → + 1 = **0.999**. Slightly below 1 — Laith's version (no `1 +` on top) can go a bit below 1
for very common tokens; scikit-learn's can't. Both effectively "weaken, don't delete".
</details>

<details><summary>8. 🔴 Why can TF-IDF think "free" in "FREE entry to win" and "free" in "are you free tonight?" are the same?</summary>

It only counts letters-in-a-row; it has no idea of meaning. Pairs help a little (`free_entry` vs `free_tonight`); real meaning
needs much bigger models (word embeddings), which the project doesn't use.
</details>

## Common mistakes

| student says | the truth |
|---|---|
| "IDF is per message" | IDF is per **token**, computed once over the whole training collection. TF is per message. |
| "Compute IDF with the test messages too" | Leakage (Lesson 05). Fit on training; reuse for new messages. |
| "TF-IDF understands meaning" | It counts. "free" (no money) = "free" (no time). |
| "DF = how many times the token appears" | How many **messages** contain it. Use `set()`. |
| "Normalising loses information" | It loses only the **length** — which we don't want anyway. |

## 📝 Summary

> * **Bag of words**: one row per message, one column per token, count.
> * **TF** = count ÷ tokens in this message. **DF** = number of messages containing it. **IDF** = ln(N / (1 + DF)) + 1.
> * **TF × IDF**: heavy only if frequent **here** and rare **elsewhere**.
> * **L2**: divide by the length so every row has length 1 and only the mix counts.
> * IDF is **learned** from training messages, saved in the bundle and reused.

## Class activities

1. **Paper TF-IDF (20 min).** 4 short SMS on cards. Groups compute DF and IDF (calculator: `ln`), then TF-IDF for one SMS,
   then its length and the normalised row.
2. **Guess the weight (5 min).** 6 words from the SMS data — the class orders them by IDF before seeing the DF counts.
3. **The party game (5 min).** "Find the student who…" — the class must give the rarest description. Connect to IDF.
4. **Break it (5 min).** Remove `set()` in the notebook and see how the weights change.

## In your project

| Project | Where |
|---|---|
| [SpamClassifier](../../10_SpamClassifier/START_HERE.md) | `model/features.py` → `FeatureEngineer.fit` (you, stage 3), `FeatureEngineer.tfidf_row` (you, stage 3), `FeatureEngineer.transform` (you, stage 3) · theory [`03_tfidf`](../../10_SpamClassifier/01_theory/03_tfidf.md) |

**you** = you write it in that stage of `04_build/` · **given** = it comes ready-made in `starter/`, and you
must still be able to explain it. To see it working, follow your project's `07_guide/run_it.md`.

## 🎬 Watch & explore

| | |
|---|---|
| <a href="https://www.youtube.com/watch?v=zLMEnNbdh4Q"><img src="https://img.youtube.com/vi/zLMEnNbdh4Q/mqdefault.jpg" width="240" alt="video"></a> | **DataMListic — TF-IDF explained**. TF, IDF and their product with pictures. |
| <a href="https://www.youtube.com/watch?v=vZAXpvHhQow"><img src="https://img.youtube.com/vi/vZAXpvHhQow/mqdefault.jpg" width="240" alt="video"></a> | **Calculate TF-IDF in NLP (simple example)**. A full calculation by hand, like Part 2. |

**Read more:**
* Stanford IR book — [Inverse document frequency](https://nlp.stanford.edu/IR-book/html/htmledition/inverse-document-frequency-1.html)
* At home: run the worked example, then add a 4th SMS and watch every IDF change.
