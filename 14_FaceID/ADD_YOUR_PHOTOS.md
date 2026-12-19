# Adding your own photos (and other people's - with consent)

The model starts with the 40 Olivetti people. This page adds **you** as person number 41, trains
again, sends the new model to the server, and tests it the way the proposal asks: 10 new photos,
taken on another day, at least 8 recognised.

> **Consent first.** Faces are biometric data. Photograph only yourself, or people who signed a
> consent form (keep the paper). Never "just to test" with a classmate who did not sign.

## 0. Once: the faces and an admin

```bash
cd 14_FaceID/solution            # or your own copy of the starter, after stage 7
python download_data.py          # if you did not do it yet
python add_user.py admin admin training     # asks for the password
```

## 1. Take 10 good photos

| Do | Why |
|---|---|
| look at the camera, the whole face visible | the detector looks for a frontal face |
| change a little between photos: smile / no smile, glasses on / off, turn the head slightly | the model learns you, not one picture |
| light from the front (a window in front of you, not behind) | a dark face is cut badly |
| one face in the photo | the biggest face is taken |
| JPEG (.jpg), at most 2 MB each | the same rules as the server |

Two ways to get them:

**A. With the window and the computer's camera**

```bash
python run_trainer.py
```

People tab → type a name (lowercase letters, digits and `_`, for example `ryan`) → tick
**the consent form is signed** → **Take 10 photos**. Look at the camera for a few seconds; it
takes a photo every 0.3 s and keeps only the ones with a face.

**B. From files (a phone is fine)** - put exactly 10 JPEGs in one folder, then either:

- in the window: People tab → name → tick consent → **Choose 10 photos...**, or
- in the terminal: `python add_person.py ryan path/to/folder --consent-signed`

A photo without a face is refused with its file name - replace it and try again.

## 2. What happened

```
data/consented/ryan/01.png ... 10.png     the 10 faces, already cut to 64 x 64 grey
faceid_training.db -> people              ryan | consented | 10 photos | today's date
```

Your photos are NOT uploaded anywhere and NOT committed to git (`.gitignore` keeps
`data/consented/` out). The server never receives them - only the trained numbers.

## 3. Train again and deploy

```bash
python train.py                  # "41 people ..." - or the Train tab in the window
python deploy.py admin [server-ip]    # asks for the password; the server now knows you too
```

Your 10 photos are split like everyone's: 6 to train, 2 to validation, 2 to test. The People tab
shows your validation accuracy next to your name.

## 4. The test of the proposal: 10 NEW photos, another day

Take 10 new photos **on another day**, in another light, and save them as JPEGs in
`data/own_test/ryan/`. Then:

```bash
python check_own.py data/own_test/ryan ryan      # what you will see looks like this (an example):
```

```
01.jpg               ryan            0.81
02.jpg               unknown         0.29
...
9 of 10 recognised   (target: at least 8 of 10)
```

`python evaluate.py` also shows the "consented" group separately from the Olivetti group - that
is the bias check of the proposal. Or try it live: `python run_camera.py` → **Take photo**.

## 5. When it does not work

| You see | Try |
|---|---|
| "no face was found" | more light on the face, look straight, move closer |
| often "Unknown person" | your training photos are too alike or the light today is very different - add variety, retake 10, train again |
| another person's name | your photos are dark or blurred; check `data/consented/<name>/` - those are what the model learned |
| fewer than 8 of 10 | write it in the book with the reason (light? glasses? angle?) - an honest result counts |

## 6. Delete a person

In the window: People tab → select → **Delete the selected person**, or
`python add_person.py ryan --delete`. The row and the photos are deleted together. Train and
deploy again, so the model forgets them too.
