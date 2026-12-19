# 01 · Faces as numbers, and the split per person

## Words you need

| Word | Meaning |
|---|---|
| pixel | one number 0 (black) .. 255 (white) |
| vector | the 64 x 64 pixels in one row of 4,096 numbers |
| histogram equalisation | spreading the brightness so a dark photo and a light one look alike |
| Haar cascade | OpenCV's classic face detector (Viola & Jones, 2001) |
| split per person | each person's photos go 6 / 2 / 2 to train / validation / test |

## The data

**Olivetti / ORL** (AT&T Laboratories Cambridge, 1992-94): 400 photos, 40 people, 10 each,
64 x 64 grey, with changes in light, expression and glasses. `download_data.py` downloads it
(1.4 MB) - the dataset is not stored in our repository; only a few example pictures appear in
the notebooks and screenshots. Credit: AT&T Laboratories
Cambridge.

Most people in it are men with light skin. A model can work worse on people unlike the
training set, so the proposal measures accuracy per group: here "olivetti" vs "consented"
(the photos you take yourself, in another light and another camera).

## From a photo to 4,096 numbers

```
camera frame (640 x 480, colour)
  -> grey
  -> Haar finds the face box; cut it with 15% more around (hair and chin, like Olivetti)
  -> resize to 64 x 64
  -> equalise the histogram
  -> divide by 255, one row of 4,096 values 0..1
```

The SAME steps run on the training photos and on the server - otherwise the model sees a
different kind of picture than it learned from (`ml/cropper.py` is used by both).

**Equalisation costs a little here**: on Olivetti validation accuracy went from 0.925 (raw) to
0.912-0.925 (equalised), because the photos were all taken in the same room. It is there for
the camera photos taken in another light. Write this in the book: a choice with a price.

## The face detector needs a border

A small photo that is already cut tightly around the face (like Olivetti) is NOT found by the
Haar detector: it found only 3.5% of them. With a 16 pixel border and 3 times bigger, it finds
96.8% of them - and still no face in noise or in a smooth ramp. That is `is_small_face`.

## The split per person

| | photos per person | 40 people |
|---|---|---|
| train | 6 | 240 |
| validation | 2 | 80 |
| test | 2 | 80 |

Every person appears in every part, but **the same photo never appears twice**
(`test_no_photo_in_two_parts`). The mean face, the eigenfaces and the scale are computed from
the 240 training photos only.

## Common mistakes

- `train_test_split` on all 400 photos: some people get 9 training photos and others 3.
- Equalising the camera photos but not the training photos.
- One test photo is 1.25%: 0.925 vs 0.938 is ONE photo. Report several splits.
