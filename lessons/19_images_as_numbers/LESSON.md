# Lesson 19 — How a computer sees a picture: pixels, normalisation, equalisation

> **For:** Ryan (FaceID stage 1) &nbsp;·&nbsp; **Time:** 45 – 60 min
> **Before:** Lesson 00 §1–3; Lesson 02 &nbsp;·&nbsp; **After this:** Lessons 34, 20

**In one sentence:** for a computer a picture is a table of brightness numbers — and before the model sees it, we
stretch the brightness (equalisation) and shrink the numbers around 0 (normalisation), in exactly the same way every time.

## 🗺️ The map of this lesson

```mermaid
flowchart LR
    C["camera frame<br/>640×480×3 (BGR)"] --> G["2 · grey<br/>one table"]
    G --> F["crop & resize<br/>64×64"]
    F --> E["4 · equalise<br/>(stretch brightness)"]
    E --> N["3 · normalise<br/>÷ 255, minus the average"]
    N --> M["PCA and the model<br/>(Lessons 34, 20)"]
```

## The story

> Ryan's FaceID looks at a face through the laptop camera and says who it is — or "unknown person". In Ryan's bright bedroom
> it works well. In the classroom — dim light, a window behind the student — it says "unknown" to everyone. Nothing
> crashed. The problem is in **how the computer sees** the picture: for the computer, a picture is just a table of
> numbers, and a dark picture is a table of **small** numbers it was never trained on. This lesson is about that table,
> and the two tricks that make dark and bright faces look alike to the model.

### 🌍 Real world

* Your **phone camera** already fixes light for you ("auto-exposure", "HDR") — it changes the numbers before you see them.
* **Photo editors** (the "Levels" or "Auto contrast" button) do the stretching of Part 4.
* **Hospitals** enhance the contrast of X-rays so doctors can see soft tissue — the same histogram trick.
* Every **face unlock** and **video-call background blur** starts from exactly this table of numbers.

## Words you need

| word | meaning |
|---|---|
| **pixel** | one dot of the picture; in grey: a number from 0 (black) to 255 (white) |
| **resolution** | how many pixels: Ryan's faces are 64 × 64 = 4,096 numbers |
| **channel** | one table of numbers; colour pictures have 3 (red, green, blue) |
| **histogram** | a chart of how many pixels have each brightness |
| **normalisation** | rescaling the numbers so they are small and around 0 (Lesson 02's z-score) |
| **histogram equalisation** | spreading the brightness so a dark picture uses the whole range 0–255 |
| **train/serve skew** | the camera path prepares the picture differently from training → silent wrong answers |

---

## 1. Zoom in until you see numbers

![zooming into a face](figs/zoom.gif)

Start smaller — a smiley of 8 × 8 = 64 numbers:

![a smiley as numbers](figs/pixel_art.png)

Now a real face — the first of Ryan's Olivetti faces (AT&T Laboratories Cambridge). 64 × 64 grey pixels are **4,096
numbers**. The dark of the eye is a cluster of smaller numbers (77, 86, 94, 96); the skin around it is about 150. The
model never "sees a face" — it sees this table.

## 2. Colour = three tables — and the BGR trap

![RGB channels](figs/channels.png)

A colour picture has three tables: how much **R**ed, **G**reen and **B**lue in each pixel. OpenCV (the camera library)
stores them in the order **B, G, R**. Show a camera frame in a window without `cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)` and
faces turn blue. FaceID turns every face into **one grey table** anyway (`COLOR_BGR2GRAY` in `FaceCropper`): colour doesn't tell
who it is, and one table is 3× less work.

## 3. Normalisation — small numbers around 0

Models learn much better with small numbers around 0 than with 0 … 255 (the same reason as Lesson 02 §4). Two steps:

```
step 1:  pixel / 255                      → between 0 and 1
step 2:  (x − 0.5042) / 0.2894            → a z-score: mean ≈ 0, spread ≈ 1
```

**By hand, pixel 200:**

```
200 / 255 = 0.784
(0.784 − 0.5042) / 0.2894 = 0.280 / 0.2894 = 0.97      → "about one step brighter than an average pixel"
```

**Pixel 30:** 30 / 255 = 0.118 → (0.118 − 0.5042) / 0.2894 = −0.387 / 0.2894 = **−1.34** ("1.3 steps darker").

![normalisation](figs/normalise.png)

**Where do 0.5042 and 0.2894 come from?** They are the average and the standard deviation (Lesson 00 §2–3) of **all
pixels of Ryan's 240 training faces** (after equalisation, §4). Whatever the numbers are, they are learned on the training
faces, saved, and used **everywhere** — with other numbers the camera faces become numbers the model never saw, and
accuracy collapses with no error message (the same bug as Lesson 18 §5).

**Ryan's FaceID** does step 1 (`normalise()`: equalise, then ÷ 255). Step 2 is done by PCA: it subtracts the **average
face** — one average per pixel, learned on the training faces and saved in the bundle (`PCA.mean`). The z-score comes
last: `PCA.coefficients` divides each of the 50 PCA numbers by its spread on the training faces, so the classifier
sees numbers with std 1 — the same idea, on 50 numbers instead of 4,096 pixels.

## 4. Histogram equalisation — make a dark face look normal

### The problem, moving

Watch the same face as the room gets darker and brighter. On the left the camera picture, in the middle its numbers
(grey = before, blue = after equalisation), on the right what the model gets after equalisation:

![the light changes](figs/light_change.gif)

When the light drops to 25 %, **every one of the 4,096 numbers of this face changes** — the average pixel falls from 162 to
40. A model trained on normal faces has never seen a face made of such small numbers. After equalisation the face looks
almost the same in every light. (Notice one cost: in very dark pictures equalisation also stretches the **noise** — small
differences become big ones.)

And the training photos themselves differ in brightness — because of the light, the camera **and** the skin tone:

![training faces' brightness](figs/face_brightness.png)

That last reason matters: a model that only works well on bright photos works worse for people with darker skin. Equalising
every face is one guard; checking the accuracy **per group** is the other (Lesson 37, and Ryan's `evaluate.py`).

### The fix

A face in dim light has all its pixels squeezed into a narrow, dark range (here 25 … 81). Equalisation **stretches** the
brightness so the picture uses the whole range 0 … 255.

![equalisation](figs/equalize.png)

### By hand on a tiny "picture" of 10 pixels

```
pixels: 20 20 20 20 30 30 30 40 40 50          (all dark)

1. count each grey level:            20: 4     30: 3     40: 2     50: 1
2. running total (cumulative):       20: 4     30: 7     40: 9     50: 10
3. as a share of all 10 pixels:      0.4       0.7       0.9       1.0
4. new grey = round((cdf − cdf_min) / (N − cdf_min) × 255),  cdf_min = 4, N = 10:
      20 → (4 − 4)/6 × 255  =   0
      30 → (7 − 4)/6 × 255  = 127.5 → 128
      40 → (9 − 4)/6 × 255  = 212.5 → 212
      50 → (10 − 4)/6 × 255 = 255
new pixels: 0 0 0 0 128 128 128 212 212 255     (the same picture, but using the whole range)
```

In words: each grey level moves to "the share of pixels darker than or equal to it". Crowded ranges get stretched apart;
empty ranges are skipped. The middle chart in the picture shows this mapping.

⚠️ Equalisation is part of the preparation, so it must happen in **training and with the camera**. In Ryan's FaceID
there is only **one** function for it, `normalise()` in `ml/cropper.py`, and both paths call it: the training photos
(`ml/dataset.py`) and the camera photos (`FaceCropper.from_jpeg`, `Identifier.identify_gray`). One function cannot
disagree with itself. (Two copies of the same step is a classic bug: one day someone changes one and not the other.)

## 🧪 Worked example: the whole preparation in a few lines

```python
import numpy as np

def equalize(img):                                   # what cv2.equalizeHist does
    hist = np.bincount(img.ravel(), minlength=256)
    cdf = hist.cumsum()
    cdf_min = cdf[cdf > 0][0]
    lut = np.round((cdf - cdf_min) / (cdf[-1] - cdf_min) * 255).clip(0, 255).astype(np.uint8)
    return lut[img]

tiny = np.array([20, 20, 20, 20, 30, 30, 30, 40, 40, 50], dtype=np.uint8)
print(equalize(tiny))                                # [  0   0   0   0 128 128 128 212 212 255]

MEAN, STD = 0.5042, 0.2894                           # learned on the training faces - never recompute on the camera
pixels = np.array([0, 30, 128, 200, 255])
print(((pixels / 255 - MEAN) / STD).round(2))        # [-1.74 -1.34 -0.01  0.97  1.71]
```

## 5. Common mistakes

| student says | the truth |
|---|---|
| "The model sees the face like we do" | It sees 4,096 numbers. Change the light and every number changes. |
| "Normalise the camera with its own average" | That's skew. Use the saved training numbers. |
| "Equalisation is just to make pictures prettier" | It is part of the input preparation — the model's contract. |
| "Colour helps recognise a face" | Not much — and grey is 3× less data. FaceID uses one grey table. |

## 📝 Summary

> * A grey picture = a table of numbers 0 (black) … 255 (white); 64 × 64 = 4,096 numbers. Colour = 3 tables (OpenCV: **BGR**).
> * **Equalisation** stretches the brightness using the cumulative histogram, so dark and bright faces look alike.
> * **Normalisation**: x / 255, then subtract the training average (Ryan: the average face, saved in the bundle) — the
>   same saved numbers in training and with the camera.
> * Both steps are part of the model: the **same** preparation in training and with the camera, or silent wrong answers.

## 6. Activities

1. **Pixel art (10 min).** 8 × 8 squared paper: students write numbers 0–255 to draw a smiley; a neighbour shades it.
2. **By hand (5 min).** Normalise pixels 0, 128, 255 with the project's numbers.
3. **Live:** in `14_FaceID/02_examples/01_faces_and_preparation.ipynb`, darken a face and run `cv2.equalizeHist`.

## 7. Do it yourself

<details><summary>1. Normalise pixels 0, 128 and 255.</summary>

0 → (0 − 0.5042)/0.2894 = **−1.74** · 128 → 0.502 → **−0.01** · 255 → 1.0 → (1 − 0.5042)/0.2894 = **1.71**.
</details>

<details><summary>2. Equalise: 10, 10, 60, 60, 60, 60 (6 pixels).</summary>

counts 10: 2, 60: 4 · cumulative 2, 6 · cdf_min 2, N 6 · 10 → 0 · 60 → (6 − 2)/4 × 255 = **255**. A dark/darker picture
becomes black/white.
</details>

<details><summary>3. How many numbers in one 640 × 480 colour camera frame?</summary>

640 × 480 × 3 = **921,600**.
</details>

<details><summary>4. 🟢 A pixel is (B, G, R) = (0, 0, 255) in OpenCV. What colour is it?</summary>

Pure **red** — the order is B, G, R, so the 255 is the red channel.
</details>

<details><summary>5. 🟡 After normalisation a pixel is −1.0. What was the original pixel (0–255)?</summary>

x = −1.0 × 0.2894 + 0.5042 = 0.2148 → × 255 = **55**.
</details>

<details><summary>6. 🔴 Ryan computes a new average face from today's camera photos and subtracts that one. Why can that ruin the answers?</summary>

The model learned with the average face of the **training** photos. Another average shifts every pixel by a different amount
than in training — the face becomes numbers the model never saw. It's train/serve skew (Lesson 18). That is why the average
face is saved in the bundle.
</details>

## 8. In your project

| Project | Where |
|---|---|
| [FaceID](../../14_FaceID/START_HERE.md) | `ml/cropper.py` → `FaceCropper.cut` (you, stage 5), `normalise` (you, stage 1) · `ml/dataset.py` → `load_olivetti` (you, stage 1) · theory [`01_faces_as_numbers`](../../14_FaceID/01_theory/01_faces_as_numbers.md) |

**you** = you write it in that stage of `04_build/` · **given** = it comes ready-made in `starter/`, and you
must still be able to explain it. To see it working, follow your project's `07_guide/run_it.md`.

## 🎬 Watch & explore

| | |
|---|---|
| <a href="https://www.youtube.com/watch?v=06OHflWNCOE"><img src="https://img.youtube.com/vi/06OHflWNCOE/mqdefault.jpg" width="240" alt="video"></a> | **Computerphile — Digital Images**. How a picture becomes numbers, and colour channels. |
| <a href="https://www.youtube.com/watch?v=15aqFQQVBWU"><img src="https://img.youtube.com/vi/15aqFQQVBWU/mqdefault.jpg" width="240" alt="video"></a> | **Images, Pixels and RGB**. A short beginner explanation. |

**Play with it:**
* Setosa — [Image Kernels explained visually](https://setosa.io/ev/image-kernels/) (also for the extra Lesson 22)
* OpenCV docs — [Histogram equalization](https://docs.opencv.org/4.x/d5/daf/tutorial_py_histogram_equalization.html)
