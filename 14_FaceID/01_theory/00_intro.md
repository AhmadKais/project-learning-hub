# 00 · What FaceID does

## Words you need

| Word | Meaning |
|---|---|
| closed set | the system knows a fixed list of people; everyone else is "unknown" |
| eigenface | a direction in which faces differ, shown as a picture |
| PCA | finding those directions (unsupervised - no names needed) |
| softmax | turning scores into probabilities for the 40 people (supervised) |
| reconstruction | rebuilding a photo from its k numbers - "how the model sees it" |
| consent | written permission to photograph someone - a must for biometric data |

## The problem

A photo of a face arrives from a camera or a file. FaceID answers one of three things:

| Answer | When |
|---|---|
| **person_07**, confidence 0.94 | the face belongs to someone it knows |
| **Unknown person** | it is a face, but the model is not sure whose |
| **Not a face** | no face was found, or the photo does not look like a face at all |

A 64 x 64 photo is **4,096 numbers**, but each person has only **6 training photos**. A model
with 4,096 weights per person would learn the 240 training photos by heart and fail on new
ones. So the photo is first reduced to **50 numbers** with PCA, and the classifier learns from
those.

## The whole system on one page

```
 machine A: training station              machine B: identification server       entry station
 ---------------------------               -------------------------------         -------------
 Olivetti (400 photos) + consented people   run_server.py                          run_camera.py
   -> cut, 64x64, equalise                   TLS, thread per client     <- JPEG --  camera / file
   -> PCA (Gram trick, power iteration)      FaceCropper -> PCA -> Softmax           name, confidence,
   -> Softmax (from scratch) + callbacks     -> RejectRule                --------> rebuilt face
   -> thresholds from 10 "strangers"         SQLite: requests (result only, no image)
   -> bundle + sha256        ---deploy--->
```

Without the bundle from machine A, machine B cannot identify anyone - a serial link. The three
columns are three programs. One computer is enough: run each in its own terminal (the steps:
[`07_guide/run_it.md`](../07_guide/run_it.md)); a second computer is optional.

## One photo, step by step

1. **Cut**: the face detector (OpenCV Haar) finds the face; cut, grey, 64 x 64, equalise.
2. **Project**: subtract the mean face, multiply by the 50 eigenfaces -> 50 numbers.
3. **Is it a face?** rebuild the photo from the 50 numbers; a big difference -> not a face.
4. **Who?** softmax on the 50 numbers -> 40 probabilities. The biggest is 0.94.
5. **Sure enough?** 0.94 >= 0.37 -> "person_07". Under 0.37 -> "Unknown person".

## The results (more in `06_solve/FINISHED.md`)

| | Ours | Target |
|---|---|---|
| test accuracy, 40 people | 0.938 (0.932 ± 0.006 over 5 splits) | >= 0.88 |
| strangers rejected / known accepted | 0.96 / 0.88 | >= 0.80 / >= 0.85 |
| time for one photo | 16 ms | < 200 ms |

## Common mistakes

- Computing the mean face on ALL photos - the test photos then leak into the model.
- Thinking "Unknown" is a bug: it is a decision, made by a threshold you chose.
- Keeping the photos people send - the server keeps only the answer.
