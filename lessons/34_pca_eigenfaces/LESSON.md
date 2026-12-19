# Lesson 34 — PCA and eigenfaces: 4,096 pixels → 50 numbers

> **For:** Ryan (FaceID stage 2) &nbsp;·&nbsp; **Time:** 2 × 45 min
> **Before:** Lesson 19 (images as numbers), Lesson 00 (vectors, the dot product) &nbsp;·&nbsp; **After this:** the PCA and power-iteration chapters of the book

**In one sentence:** PCA finds the few directions in which the photos differ most, so every face can be described by 50
numbers instead of 4,096; power iteration finds those directions by multiplying again and again, and the Gram trick makes
it fast by working on a 240 × 240 matrix instead of a 4,096 × 4,096 one.

## 🗺️ The map of this lesson

```mermaid
flowchart LR
    A["1 · Neighbouring pixels<br/>say the same thing"] --> B["2 · The direction of<br/>the biggest spread"]
    B --> C["3 · Power iteration:<br/>multiply and repeat"]
    C --> D["4 · The Gram trick"]
    D --> E["5 · Eigenfaces and<br/>rebuilding a face"]
    E --> F["6 · How many to keep,<br/>and 'is it a face?'"]
```

## The story

> Ryan's FaceID has 240 training photos: 40 people, 6 photos each, 64 × 64 grey pixels — **4,096 numbers per photo**.
> The softmax classifier (Lesson 20) would need 4,096 × 40 = 163,840 weights, learned from only 240 photos. That is a
> recipe for overfitting (Lesson 01). But look at a face: a pixel on the cheek and the pixel next to it are almost always
> equally bright. Most of those 4,096 numbers repeat each other. If we could find the few **directions** in which faces
> really differ — light from the left, a wide face, glasses, a smile — each photo could be described by a short list of
> "how much of each". That is PCA, and the directions, drawn as pictures, are called **eigenfaces**.

### 🌍 Real world

* **Eigenfaces** (1991) was one of the first face-recognition methods that worked; it is still taught because every idea in
  it — compressing, comparing, "is this even a face?" — appears in modern systems.
* **Image and video compression** use the same idea: keep the few components that carry the picture, drop the rest.
* **Google's PageRank** finds the most important web pages with **power iteration** — the same loop as in this lesson, on a
  matrix with billions of rows.
* Scientists use PCA to draw a 20,000-gene experiment as a 2-D picture.

## Words you need

| word | meaning |
|---|---|
| **dimension** | how many numbers describe one example: 4,096 for a photo |
| **centring** | subtracting the average photo, so every pixel has average 0 |
| **variance (spread)** | how far the values are from their average, on average (squared) — Lesson 00 |
| **direction** | a vector of length 1: which mix of pixels we look along |
| **projection** | one photo's position along a direction = the dot product photo · direction |
| **principal component** | the direction of the biggest spread; the 2nd is the biggest spread at a right angle to the 1st, and so on |
| **eigenvector / eigenvalue** | a vector v that a matrix only stretches: G·v = λ·v. λ (lambda) is how much |
| **eigenface** | a principal component of face photos, shown as a picture |
| **reconstruction** | rebuilding a photo from its k numbers: average + Σ number × eigenface |
| **Gram matrix** | A·Aᵀ: every photo's dot product with every photo (240 × 240) |

---

## 1. Neighbouring pixels say the same thing

![two pixels, one direction](figs/pca_2d.png)

Take just two pixels next to each other on the cheek, in 300 photos. Each photo is a dot. The dots lie along a line: when
one pixel is bright, so is the other. Measuring the position **along the orange line** keeps 97 % of the differences
between the photos — two numbers have become one, and hardly anything was lost. The green direction (across the line) is
mostly noise.

PCA does exactly this with all 4,096 pixels: it finds the line of the biggest spread, then the next one at a right angle,
and so on. Each photo is then described by its position along the first k lines.

## 2. The direction of the biggest spread

![turning the line](figs/turn_line.gif)

Turn a line around the centre of the cloud and drop every photo onto it (its **shadow**, or **projection**). At some angles
the shadows are bunched together, at others they spread out. The first principal component is the angle with the **largest
spread of the shadows** — the right panel's top.

How do we find it without trying every angle? Centre the data (subtract the average photo → matrix A, one photo per row).
Then the spread along a direction u is `‖A·u‖² / N`, and the u that makes it biggest is the **top eigenvector** of the
matrix `C = Aᵀ·A`. (Why is in the 🎓 box at the end.) So the job becomes: find the eigenvectors of C with the biggest
eigenvalues.

### ✅ Quick check

<details><summary>Why subtract the average photo first?</summary>

Without it, the first "direction" would just point from zero to the average face — it would describe how bright faces are
in general, not how they **differ**. And `‖A·u‖²` is only the spread when every column has average 0.
</details>

## 3. Power iteration: multiply, normalise, repeat

![power iteration](figs/power_iteration.gif)

Ryan doesn't use `np.linalg.eig` — the proposal says the algorithm is written by hand. **Power iteration** is a loop of four
lines:

```
start with any vector v of length 1
repeat:
    v = G · v          # multiply: the biggest-eigenvalue direction grows the most
    v = v / ‖v‖        # back to length 1
until v stops changing
λ = v · G · v          # the eigenvalue
```

Why does it work? Any starting vector is a mix of all the eigenvectors. Each multiplication stretches each part by its own
eigenvalue: the part along the biggest one grows fastest, so after a few steps it is all that is left.

### ✍️ By hand

G = [[2, 1], [1, 2]], start v = (1, 0):

```
step 1: G·v = (2, 1)          → ÷ 2.236 → (0.894, 0.447)
step 2: G·v = (2.236, 1.789)  → ÷ 2.863 → (0.781, 0.625)
step 3: (0.733, 0.680)    step 4: (0.716, 0.698)    step 5: (0.710, 0.704)    → (0.707, 0.707)
λ = v · G · v = 3
```

The answer is the diagonal (1, 1)/√2 with λ = 3. The other eigenvalue is 1, and each step shrinks the wrong part by 1/3 —
**the ratio of the two eigenvalues decides the speed**. On Ryan's faces the second eigenvalue is about half the first
(0.509), and the first eigenface takes **33 steps** to settle (tolerance 10⁻¹⁰).

**The 2nd, 3rd … eigenvector (deflation).** After finding v₁ and λ₁, remove it from the matrix: `G = G − λ₁ · v₁ · v₁ᵀ`.
Now v₁ is stretched by 0, and the same loop finds v₂. Repeat k times. That is Ryan's `top_eigen` in
`ml/power_iteration.py`:

```python
for _ in range(k):
    v = rng.normal(size=len(G)); v /= np.linalg.norm(v)
    for _ in range(max_iter):
        w = G @ v
        w /= np.linalg.norm(w)
        done = np.abs(w - v).max() < tol
        v = w
        if done:
            break
    lam = v @ G @ v
    G = G - lam * np.outer(v, v)        # deflation: the next loop finds the next one
```

Ryan's tests compare it with numpy: `test_values_like_numpy_eigh`, `test_vectors_like_numpy_eigh_up_to_sign` (an
eigenvector and its opposite are the same line, so the sign may differ), and `test_zero_matrix_does_not_crash`.

## 4. The Gram trick: the same answer from a small matrix

![the Gram trick](figs/gram_trick.png)

C = Aᵀ·A is 4,096 × 4,096 — 16.8 million numbers, and each power-iteration step multiplies by all of them. But there are
only 240 photos. The trick: work with the **small** matrix `G = A·Aᵀ` (240 × 240) instead.

If G·v = λ·v, multiply both sides by Aᵀ:

```
Aᵀ·(A·Aᵀ)·v = λ·Aᵀ·v     →     (Aᵀ·A)·(Aᵀ·v) = λ·(Aᵀ·v)
```

So `Aᵀ·v` is an eigenvector of the big matrix, **with the same eigenvalue**. Find v in the small matrix, multiply by Aᵀ,
make it length 1 — that is the eigenface. Measured on the 240 Olivetti training photos: numpy needs **6.8 s** for the big
matrix and **0.008 s** for the small one, and the top eigenvalues agree to the last digit (8943.15, 4556.06, 3015.03).
Ryan's whole `PCA.fit` with k = 50 takes about 0.6 s.

```python
def fit(self, X):
    self.mean = X.mean(axis=0)
    A = X - self.mean
    G = A @ A.T                                   # 240 x 240, not 4096 x 4096
    self.values, vecs = top_eigen(G, self.k, self.tol, self.max_iter)
    faces = A.T @ vecs                            # back to 4096 pixels
    self.faces = faces / np.linalg.norm(faces, axis=0)
```

The test `test_gram_trick_gives_the_big_matrix_components` checks this on small random data.

## 5. Eigenfaces and rebuilding a face

![eigenfaces](figs/eigenfaces.png)

Each eigenface is 4,096 numbers, so it can be drawn as a picture. *(The lessons draw their own faces; the real Olivetti eigenfaces
are in FaceID's notebook `02_examples/02_pca_and_eigenfaces.ipynb`.)* Red means "add brightness here", blue "take it away". The first ones capture the biggest
differences between the photos — here, the light and the shape of the oval; later ones capture smaller details like the
mouth.

A photo's **k numbers** are its projections on the first k eigenfaces: `z = (x − mean) · faces`. To rebuild it, go back:
`x ≈ mean + z · facesᵀ` — the average face plus "this much of eigenface 1, this much of eigenface 2 …".

![rebuilding](figs/rebuild.png)

With more numbers the rebuilt face gets closer (error 0.0059 → 0.0003). Random noise is different: the eigenfaces only know
how faces vary, so whatever k we use, the rebuilt image is a face-like blur and the error stays high (≈ 0.14). That
difference is useful (§6).

**The numbers the classifier sees.** Ryan divides each of the k numbers by its spread on the training photos
(`PCA.coefficients`), so all of them have spread 1 — the same reason as scaling in Lesson 02. The mean and the spreads come
**from the training photos only** (`test_mean_and_scale_come_from_train_only`).

## 6. How many to keep, and "is it a face at all?"

![how much is kept](figs/explained.png)

Each eigenvalue is the spread along its direction, so `λ₁ + … + λk` ÷ the total is the **share of the spread kept**
(`PCA.explained`). On Ryan's 240 training photos: 1 eigenface keeps 18.6 %, 10 keep 56.9 %, **50 keep 85.2 %**, 100 keep
93.9 %. The proposal's grid tries k ∈ {20, 50, 100}, and the tuning on validation chose **k = 50**. More is not always better:
the last components are mostly noise and lighting accidents that the classifier would learn by heart.

**The reconstruction error as a guard.** FaceID refuses images that are not faces before the classifier even looks:

```
t_face = 2 × the largest reconstruction error of the validation faces
       = 2 × 0.0247 = 0.049            (FACE_ERROR_FACTOR = 2.0, choose_t_face in ml/reject.py)
```

Measured: validation faces have an average error of 0.012; random noise has **0.088** → refused as `not_a_face`. But be
honest in the book: a smooth colour ramp has an error of only 0.011 — it passes this test. It is the Haar detector
(Lesson 25) that refuses it. Two guards, each catching what the other misses.

## 🧪 Worked example: power iteration and the Gram trick, checked against numpy

```python
import numpy as np

G = np.array([[2.0, 1.0], [1.0, 2.0]])
v = np.array([1.0, 0.0])
for step in range(1, 6):
    v = G @ v
    v = v / np.linalg.norm(v)
    print(step, np.round(v, 3))
print("lambda =", round(v @ G @ v, 3))

rng = np.random.default_rng(0)
X = rng.random((6, 1000))                 # 6 "photos" of 1,000 pixels
A = X - X.mean(axis=0)
small = np.linalg.eigvalsh(A @ A.T)[::-1][:3]     # 6 x 6
big = np.linalg.eigvalsh(A.T @ A)[::-1][:3]       # 1000 x 1000
print("small:", np.round(small, 3))
print("big:  ", np.round(big, 3))
w, V = np.linalg.eigh(A @ A.T)
face = A.T @ V[:, -1]
face /= np.linalg.norm(face)
print("check:", np.allclose(A.T @ A @ face, w[-1] * face))
# 1 [0.894 0.447]
# 2 [0.781 0.625]
# 3 [0.733 0.68 ]
# 4 [0.716 0.698]
# 5 [0.71  0.704]
# lambda = 3.0
# small: [92.667 86.572 84.844]
# big:   [92.667 86.572 84.844]
# check: True
```

## 7. Common mistakes

| student says | the truth |
|---|---|
| "PCA removes pixels" | It keeps **mixes** of all the pixels. Every eigenface uses all 4,096. |
| "I'll fit PCA on all 400 photos, it's only unsupervised" | The test photos would shape the eigenfaces — a leak (Lesson 05). Fit on train only. |
| "My eigenvector has the opposite sign from numpy's, it's wrong" | v and −v are the same direction. Compare up to sign. |
| "More components is always better" | The last ones are noise. Choose k on validation. |
| "Power iteration found the 2nd one too" | Only after deflation; without it, every loop finds the 1st again. |
| "The Gram trick is an approximation" | It is exact: the same eigenvalues, and Aᵀ·v is exactly the big eigenvector. |

## 📝 Summary

> * Neighbouring pixels repeat each other, so faces live near a **small number of directions**.
> * **PCA**: centre the photos; the directions of the biggest spread are the top eigenvectors of Aᵀ·A.
> * **Power iteration**: v = G·v, normalise, repeat; λ = v·G·v. **Deflation** (G − λ·v·vᵀ) gives the next one. The
>   eigenvalue ratio decides the speed.
> * **Gram trick**: eigenvectors of the small A·Aᵀ (240 × 240), times Aᵀ → the eigenfaces. Exact, and 6.8 s → 0.008 s.
> * A photo → k numbers (projections); back → average + Σ numbers × eigenfaces. k = 50 keeps 85 % of the spread.
> * A high **reconstruction error** means "not a face" — one guard of two (the Haar detector is the other).

## 8. Activities

1. **Human power iteration (10 min).** Pairs: one student holds G = [[2, 1], [1, 2]] on paper, the other a vector. Multiply,
   normalise (a calculator is fine), pass it back. Who reaches (0.707, 0.707) first from (0, 1)? From (1, −1)? (Trick: (1, −1)
   is the other eigenvector — it never moves.)
2. **Predict, then run (10 min).** `python visualize.py --only rebuild`. Before running, guess the error at k = 1 and
   k = 50. Then change the noise to a black image (`np.zeros`). Is it refused?
3. **Your own eigenfaces (15 min, Ryan).** In the stage-2 notebook, draw the first 8 Olivetti eigenfaces and give each a
   name ("light from the left", "glasses" …). Put them in the book with the AT&T credit.

## 9. Do it yourself

<details><summary>1. 🟢 A photo has 64 × 64 pixels. With k = 50, how many numbers describe it, and by what factor is that smaller?</summary>

50 instead of 4,096 → about 82 times fewer.
</details>

<details><summary>2. 🟡 G = [[3, 0], [0, 1]], start v = (1, 1)/√2. Do two steps of power iteration. Where is it going?</summary>

G·v ∝ (3, 1) → (0.949, 0.316); G·v ∝ (2.846, 0.316) → (0.994, 0.110). It goes to (1, 0), λ = 3. Each step shrinks the y part
by 1/3.
</details>

<details><summary>3. 🟡 With 240 photos, how many eigenfaces can have a non-zero eigenvalue? Why?</summary>

At most 239: the small matrix is 240 × 240, and centring removes one more (the 240 centred photos add up to zero). This is
also why the Gram trick loses nothing — the big matrix has no more non-zero eigenvalues than the small one.
</details>

<details><summary>4. 🔴 Ryan adds 10 new people (60 photos), forgets to re-fit PCA and only retrains softmax. What goes wrong?</summary>

The eigenfaces describe how the old 40 people differ. New faces are still described (any face can be projected), but less
well, and the mean and spreads are from the old photos. The reconstruction errors of the new people may also be higher, so
the `not_a_face` threshold could refuse them. Re-fit PCA, then retrain softmax, then choose the thresholds again — in that
order, which is what `train.py` does.
</details>

<details><summary>5. 🔴 Why is v·G·v the eigenvalue?</summary>

If G·v = λ·v and ‖v‖ = 1, then v·G·v = v·(λ·v) = λ·(v·v) = λ·1 = λ.
</details>

<details><summary>🎓 For the defence: why is the best direction an eigenvector?</summary>

We want the u with ‖u‖ = 1 that makes the spread `uᵀ·C·u` biggest (C = Aᵀ·A / N). Write u as a mix of C's eigenvectors
(they are at right angles to each other because C is symmetric): u = Σ cᵢ·eᵢ with Σ cᵢ² = 1. Then uᵀ·C·u = Σ λᵢ·cᵢ². That is
an average of the eigenvalues with weights cᵢ², so it is largest when all the weight is on the biggest λ: u = e₁. The
second-best direction at a right angle to e₁ is e₂, and so on.
</details>

## 10. In your project

| Project | Where |
|---|---|
| [FaceID](../../14_FaceID/START_HERE.md) | `ml/pca.py` → `PCA.fit` (you, stage 2), `PCA.recon_error` (you, stage 2), `PCA.explained` (you, stage 2) · `ml/power_iteration.py` → `top_eigen` (you, stage 2) · theory [`02_pca_gram_trick`](../../14_FaceID/01_theory/02_pca_gram_trick.md) |

**you** = you write it in that stage of `04_build/` · **given** = it comes ready-made in `starter/`, and you
must still be able to explain it. To see it working, follow your project's `07_guide/run_it.md`.

## 🎬 Watch & explore

* *Principal component analysis, step by step* — [search on YouTube](https://www.youtube.com/results?search_query=StatQuest+PCA+step+by+step)
* *Eigenvectors and eigenvalues* (3Blue1Brown, Essence of linear algebra) — [search on YouTube](https://www.youtube.com/results?search_query=3blue1brown+eigenvectors+and+eigenvalues)
* *Eigenfaces* — [search on YouTube](https://www.youtube.com/results?search_query=eigenfaces+face+recognition+explained)
* Turk and Pentland, *Eigenfaces for Recognition* (1991) — the original paper, readable after this lesson
* The Olivetti faces: AT&T Laboratories Cambridge — credit them wherever their photos appear
