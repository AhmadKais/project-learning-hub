# Lesson 08 — How close are two things? Arrows, distance, the dot product and cosine

> **For:** Ryan (FaceID) · Seif (WineGrader stage 3) &nbsp;·&nbsp; **Time:** 2 × 45 min
> **Before:** Lesson 00 §5 (Σ), §6 (roots), §10 (distance); Lesson 02 &nbsp;·&nbsp; **After this:** Lesson 15 (k-NN)

**In one sentence:** draw every wine or face as an arrow of numbers; two things are similar when their arrows **end close
together** (distance) or **point the same way** (cosine) — and choosing between the two is a decision you must defend.

## 🗺️ The map of this lesson

```mermaid
flowchart LR
    A["1 · A wine / a face<br/>is an arrow"] --> B["2 · Distance<br/>(p = 2, p = 1, weights)"]
    B --> C["3 · Dot product<br/>and length"]
    C --> D["4 · Cosine =<br/>dot ÷ lengths"]
    D --> E["5 · Distance<br/>or angle?"]
    E --> F["6 · On the real<br/>wines and faces"]
```

## The story

> Seif's sommelier tastes a new wine and asks: *"which wines that we already graded is it most like?"* Ryan's app takes a
> new photo and asks: *"which of the 240 training photos is it most like?"* Both need **one number per pair**: how close
> are these two? Then they can sort and look at the nearest ones (Lesson 15). This lesson builds that number — in two
> different ways, from geometry.

## Words you need

| word | simple meaning | example |
|---|---|---|
| **vector** | a list of numbers, drawn as an arrow from (0, 0) — Lesson 00 §10 | wine A = (2, 1) |
| **dimension** | one position in the list = one feature | 2 features → a page; Seif 12, Ryan 50 → can't draw, same maths |
| **distance** (Euclidean, p = 2) | the straight line between the two ends: √(sum of the squared differences) | from (1, 1) to (2, 1) = 1 |
| **Manhattan distance** (p = 1) | the sum of the differences, like walking city blocks | from (1, 1) to (0, 3) = 3 |
| **length** of a vector | its distance from (0, 0) | |(3, 4)| = 5 |
| **dot product** a · b | multiply the numbers in matching positions, then add | (1, 1) · (2, 1) = 3 |
| **cosine similarity** | dot product ÷ (length × length) = the cosine of the angle | 0.949 |

---

## Part 1 — A wine is an arrow

> 📖 Seif keeps two features to start: alcohol and sulphates, both **z-scored** (Lesson 02) — 0 = an average wine, 1 = one
> standard deviation above average. Now every wine is just two numbers: a point on squared paper, or an **arrow** from the
> corner to that point.

![wines as arrows](figs/arrows.png)

* The new wine N = (1, 1): a bit stronger than average, a bit more sulphates.
* Wine A = (2, 1): stronger still.
* Wine B = (4, 2): the **same mix** as A, but extreme — 4 standard deviations of alcohol. **Same direction, longer arrow.**
* Wine C = (0, 3): average alcohol, very high sulphates. A different direction.

Ryan's faces work the same way: each photo becomes **50 PCA numbers** (Lesson 34), an arrow in 50 dimensions. Nobody can
draw that — but the arithmetic below works exactly the same, just with longer lists.

## Part 2 — Distance: how far apart do the arrows end?

The straight line between the two ends — Pythagoras (Lesson 00 §10):

```
N to A:  √((2−1)² + (1−1)²) = √(1 + 0) = √1  = 1.000
N to B:  √((4−1)² + (2−1)²) = √(9 + 1) = √10 = 3.162
N to C:  √((0−1)² + (3−1)²) = √(1 + 4) = √5  = 2.236
```

Nearest first: **A, C, B**. B has A's mix but is a very different wine — the distance sees that.

### Skip the root (Ryan)

Ryan only needs to know **which** training face is nearest, not how far. The root never changes the order (if 1 < 5 < 10,
then √1 < √5 < √10), so `NearestNeighbour.distances` returns the **squared** distance: 1, 10, 5 — same order, less work.

### Walk the blocks: p = 1 (Seif)

**Manhattan distance** adds the differences without squaring — like walking city blocks instead of flying:

```
N to A:  |2−1| + |1−1| = 1        N to B:  3 + 1 = 4        N to C:  1 + 2 = 3
```

Squaring makes **one big difference** count a lot; p = 1 treats all differences more equally. Seif's `weighted_minkowski`
has both — p is a setting, and his tuning chose it on the data:

$$d(a, b) = \Big(\sum_i w_i\,|a_i - b_i|^p\Big)^{1/p}$$

p = 2 is the straight line, p = 1 the blocks. The **weights** wᵢ let a feature count more (2) or not at all (0) — Lesson 17
learns them. The picture shows all the points at distance 1 from the centre, for each choice:

![circles of distance 1](figs/minkowski.png)

## Part 3 — The dot product and the length

The **dot product** compares two lists position by position (Lesson 00 §5 — the shopping receipt):

```
N · A = (1 × 2) + (1 × 1) = 2 + 1 = 3
```

A feature only adds something when it is big in **both**. You will meet the dot product everywhere this year: Ryan's PCA
turns a photo into 50 numbers with 50 dot products (one per eigenface, Lesson 34), and every neuron (Lesson 20) is a dot
product plus a bias.

The **length** is the distance from (0, 0):

```
|N| = √(1² + 1²) = √2 = 1.414
|A| = √(2² + 1²) = √5 = 2.236
```

## Part 4 — Cosine similarity: do they point the same way?

Divide the dot product by both lengths:

$$\cos(N, A) = \frac{N\cdot A}{|N|\times|A|} = \frac{3}{1.414\times 2.236} = \frac{3}{3.162} = 0.949$$

The same for B and C:

```
N · B = 1·4 + 1·2 = 6        |B| = √(16 + 4) = √20 = 4.472     cos = 6 ÷ (1.414 × 4.472) = 6 ÷ 6.325 = 0.949
N · C = 1·0 + 1·3 = 3        |C| = √(0 + 9) = 3                cos = 3 ÷ (1.414 × 3)     = 3 ÷ 4.243 = 0.707
```

**A and B get exactly the same score** — B is just longer. Dividing by the lengths removes the size and leaves only the
**direction**. Watch an arrow rotate away from N and the cosine fall:

![rotating arrow](figs/rotate.gif)

| cosine | angle | meaning |
|---|---|---|
| 1 | 0° | the same direction: the same mix |
| 0.7 | 45° | partly the same |
| 0 | 90° | nothing in common |
| −1 | 180° | opposite: what is high in one is low in the other (possible with z-scores, which can be negative) |

<details><summary>✅ Quick check: a = (3, 4), b = (4, 3). Cosine, every step.</summary>

a · b = 12 + 12 = 24 · |a| = √(9 + 16) = 5 · |b| = 5 · cos = 24 ÷ 25 = **0.96**.
</details>

### One rule connects them

$$|a - b|^2 = |a|^2 + |b|^2 - 2\,a\cdot b$$

Check with N and A: 2 + 5 − 2 × 3 = **1** = the squared distance ✓. If every arrow is first divided by its length (L2,
Lesson 07), both lengths are 1 and |a − b|² = 2 − 2 cos: then distance and cosine give **the same order**. They only
disagree when the lengths differ.

## Part 5 — Distance or angle?

![same mix, different wine](figs/angle_vs_distance.png)

| | the size of the numbers means… | use |
|---|---|---|
| **Seif's wines** | real chemistry: 4 standard deviations of alcohol is a different wine from 2 | **distance** (p = 1 or 2) |
| **texts** (Laith's TF-IDF rows) | mostly how long the message is | **angle** — or L2 first, then either |
| **Ryan's faces** | how far the face is from the average face: lighting, contrast… and the person | Ryan uses **distance**; the angle is worth testing (Part 6) |

The honest answer is often "measure both" — and that is a perfect experiment for the book.

## Part 6 — On the real data

### Seif: the nearest wines, raw and scaled

![nearest wines](figs/wine_neighbours.png)

Red wine #1 of the dataset (alcohol 9.4, quality 5 → *low*). **Raw numbers:** total SO₂ (tens of mg/l) makes up about 90 %
of the distance, so the "nearest" wines are just wines with similar SO₂ — one of them is graded *high*. **Z-scored:** every
feature counts, and all 5 nearest wines are *low*. (The nearest one, at distance 0, is an exact copy of the same wine — the
duplicate trap of Lesson 05.)

### Ryan: the nearest face

![face distances](figs/face_distances.png)

**Left:** the squared distance in PCA numbers from each validation photo to every training photo. Photos of the **same
person** are clearly nearer on average (53 vs 90) — but the two hills overlap, so the single nearest photo is sometimes
someone else. **Right:** 1-NN on the 80 test photos (Ryan's `evaluate.py` prints the first two as baselines):

| compare by | test accuracy |
|---|---|
| distance, raw pixels (4,096 numbers) | 0.925 |
| distance, 50 PCA numbers (Ryan's `NearestNeighbour`) | 0.925 |
| **cosine**, 50 PCA numbers | **0.950** |

50 numbers do as well as 4,096 — that is why PCA is worth it. And the angle wins by 2 photos of 80: maybe because the length
of a face's arrow partly measures the light. Two photos is a small difference — an honest book says "a hint, worth testing
on more data", not "cosine is better".

### 🌍 Real world

* **Face unlock** on phones turns your face into an arrow of numbers and compares it with the saved one — usually by angle.
* **Song and film recommendations** compare your arrow of likes with other people's.
* **"Customers like you"** in shops: the nearest customers by distance.
* **Wine and coffee apps** find "similar taste" with the distance between flavour profiles.

---

## 🧪 Worked example: all the numbers in Python

```python
import math

def distance(a, b, p=2, w=None):
    w = w or [1] * len(a)
    return sum(wi * abs(x - y) ** p for wi, x, y in zip(w, a, b)) ** (1 / p)

def cosine(a, b):
    dot = sum(x * y for x, y in zip(a, b))
    return dot / (math.sqrt(sum(x * x for x in a)) * math.sqrt(sum(y * y for y in b)))

N = (1, 1)
wines = {"A": (2, 1), "B": (4, 2), "C": (0, 3)}
for name, v in wines.items():
    print(name, round(distance(N, v), 3), distance(N, v, p=1), round(cosine(N, v), 3))
# A 1.0 1.0 0.949
# B 3.162 4.0 0.949
# C 2.236 3.0 0.707
print(distance(N, wines["C"], p=1, w=[2, 1]))     # 4.0  - alcohol counts double
```

## Try it yourself

<details><summary>1. 🟢 The distance (p = 2) from (0, 0) to (3, 4). Then p = 1.</summary>

√(9 + 16) = √25 = **5**. p = 1: 3 + 4 = **7**.
</details>

<details><summary>2. 🟢 The dot product of (1, 2, 3) and (4, 0, −1).</summary>

4 + 0 − 3 = **1**.
</details>

<details><summary>3. 🟡 N = (1, 1), C = (0, 3), weights w = (2, 1), p = 1. Seif's distance?</summary>

2 × |0 − 1| + 1 × |3 − 1| = 2 + 2 = **4**.
</details>

<details><summary>4. 🟡 Ryan compares squared distances 12.5, 4.0 and 9.0. Which photo is nearest? Do you need the roots?</summary>

The 4.0 one. No — the root keeps the order, so the nearest stays the nearest.
</details>

<details><summary>5. 🟡 Cosine of (2, 0) and (0, 5). And of (2, 0) and (−3, 0)?</summary>

(2, 0) · (0, 5) = 0 → **0** (90°). (2, 0) · (−3, 0) = −6, lengths 2 and 3 → −6 ÷ 6 = **−1** (opposite).
</details>

<details><summary>6. 🟡 Check the rule |a − b|² = |a|² + |b|² − 2 a · b with N = (1, 1) and C = (0, 3).</summary>

|N|² = 2, |C|² = 9, N · C = 3 → 2 + 9 − 6 = 5. Directly: (0 − 1)² + (3 − 1)² = 1 + 4 = **5** ✓.
</details>

<details><summary>7. 🔴 Why must Seif z-score the wines BEFORE measuring the distance?</summary>

Raw total SO₂ is in tens (34, 67…), density in fractions (0.997). Unscaled, SO₂ makes ~90 % of the distance and the other
features barely count (Part 6). The scaler must also be **fitted on the training wines only** (Lesson 05).
</details>

<details><summary>8. 🔴 Two face photos of the same person: one in bright light, one darker. Why might cosine handle this better?</summary>

Darker light tends to make the whole arrow shorter or longer while keeping much of its direction. Cosine ignores the length;
distance doesn't. It's only a reason to **test** it — on Olivetti it won by 2 of 80 photos.
</details>

## Common mistakes

| student says | the truth |
|---|---|
| "Distance on the raw wine numbers is fine" | The feature with the biggest numbers wins. Scale first (Lesson 02). |
| "Cosine is always better" | Not for wines: the size of the numbers is real chemistry. Choose by meaning, then measure. |
| "Squared distance gives a different nearest neighbour" | Never — the root keeps the order. |
| "p = 2 is the 'correct' distance" | p is a setting. Seif lets his tuning choose it on the data. |
| "Two more correct photos proves cosine wins" | 2 of 80 is a hint. Test on more data before writing it as a result. |

## 📝 Summary

> * A wine (12 numbers) or a face (50 PCA numbers) is an **arrow**.
> * **Distance** = how far apart the ends are: p = 2 straight line, p = 1 city blocks, weights make a feature count more.
> * Ryan skips the root: the squared distance has the same order.
> * **Dot product** = multiply matching numbers and add; it is inside PCA, neurons and cosine.
> * **Cosine** = dot ÷ (length × length): the same direction = 1, whatever the length.
> * |a − b|² = |a|² + |b|² − 2 a · b — after L2, distance and cosine agree.
> * Choose by what the size **means**, then measure: on Olivetti, cosine 0.950 vs distance 0.925.

## Class activities

1. **Human arrows (10 min).** Two features on the floor (tape axes). Students stand at their "wine" point; the class finds
   the nearest by straight line and by city blocks — do they agree?
2. **Same mix, different wine (5 min).** Is a wine with double the alcohol and double the sulphates "the same wine"? Vote:
   distance or cosine?
3. **Break the scaling (10 min).** In the notebook, find the 5 nearest wines with and without z-score. How many grades
   change?
4. **Ryan's experiment (10 min).** Swap the squared distance in `NearestNeighbour.distances` for cosine and compare the
   test accuracy.

## In your project

| Project | Where |
|---|---|
| [FaceID](../../14_FaceID/START_HERE.md) | `ml/nearest.py` → `NearestNeighbour.distances` (given) · theory [`06_unknown_and_not_a_face`](../../14_FaceID/01_theory/06_unknown_and_not_a_face.md) · given code explained: [`given_code`](../../14_FaceID/07_guide/given_code.md) |
| [WineGrader](../../13_WineGrader/START_HERE.md) | `ml/metrics.py` → `weighted_minkowski` (you, stage 3) · theory [`02_scaling_and_distance`](../../13_WineGrader/01_theory/02_scaling_and_distance.md) |

**you** = you write it in that stage of `04_build/` · **given** = it comes ready-made in `starter/`, and you
must still be able to explain it. To see it working, follow your project's `07_guide/run_it.md`.

## 🎬 Watch & explore

| | |
|---|---|
| <a href="https://www.youtube.com/watch?v=e9U0QAFbfLI"><img src="https://img.youtube.com/vi/e9U0QAFbfLI/mqdefault.jpg" width="240" alt="video"></a> | **StatQuest — Cosine Similarity, Clearly Explained!!!** Two things as arrows and the angle — Parts 3–4 (his examples are texts). |
| <a href="https://www.youtube.com/watch?v=m_CooIRM3UI"><img src="https://img.youtube.com/vi/m_CooIRM3UI/mqdefault.jpg" width="240" alt="video"></a> | **codebasics — Cosine similarity, cosine distance explained**. A second explanation with Python code. |

**Play with it:**
* Khan Academy — [Vectors](https://www.khanacademy.org/math/linear-algebra/vectors-and-spaces) — if arrows still feel strange.
* At home: run the worked example, then add a third feature (pH) and a wine D of your own.
