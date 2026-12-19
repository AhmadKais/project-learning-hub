# Stage 7 - The windows, the final test, the book (3 weeks)

## What you write

| File | Functions |
|---|---|
| `controllers/camera_controller.py` | `CameraController.identify_file` |
| `controllers/train_controller.py` | `TrainController.faces_from_files`, `start_training` |

The windows (`views/`) are written - they only show things and call the controllers. Read them:
the training window (People | Train | Eigenfaces) and the entry station.

```bash
python -m pytest -q          # everything: 71 passed (72 with the real-face test)
python run_trainer.py
python run_camera.py
```

## Add yourself (with consent - your own is enough)

The full steps, with photo tips and what to do when it fails: [`ADD_YOUR_PHOTOS.md`](../ADD_YOUR_PHOTOS.md).

```bash
python add_user.py admin admin training     # asks for the password
python run_trainer.py        # People tab: your name, tick the consent, "Take 10 photos"
                             # Train tab: Train. You are now person number 41.
```

Then take **10 new photos on another day** (another light), save them as JPEGs in
`data/own_test/<your_name>/` and run `python check_own.py data/own_test/<your_name> <your_name>`.
The proposal's target: at least 8 of 10. `evaluate.py` then shows the "consented" group
separately - that is the bias check of the proposal.

## The final test - once

```bash
python evaluate.py
```

It opens the 80 test photos, measures every target of the proposal, compares with 1-NN, raw
pixels, random and scikit-learn, checks non-faces and the time. Run it once at the end. A missed
target is explained, not tuned away.

## The book - chapters and where the material is

| Chapter | Take it from |
|---|---|
| Introduction, the problem | your proposal, [`00_intro.md`](../01_theory/00_intro.md) |
| The data and the preparation | stage 1, the bias part of stage 5 |
| The algorithms | stages 2-3: Gram trick, power iteration, softmax - with the hand examples |
| Strangers and non-faces | stage 4: the experiment, the trade-off, the ramps |
| Results | tuning table, evaluate.py, mean ± std over 5 splits, your own 10 photos (x of 10, and what failed) |
| System design | the proposal's diagrams + your real classes |
| Privacy and security | consent, no images on the server, TLS, PBKDF2, the login lock, sha256, no pickle, spoofing |
| Testing | the test files; paste `python -m pytest -v` |
| User guide | screenshots ([`06_solve/FINISHED.md`](../06_solve/FINISHED.md)) and the two-machine steps |
| Summary and future | Fisherfaces, a small network on the coefficients, a liveness check |

## The defence

- Practise with [`05_defence/questions.md`](../05_defence/questions.md) - say the answers aloud.
- Be ready to change code live: "make t_prob 0.5 - what happens to strangers?", "use k = 20",
  "add a callback that prints every 10 epochs".
- Short demos: power iteration vs numpy, a changed bundle refused, a ramp answered "Not a face".

## Done when

- [ ] the book is submitted
- [ ] you answered every defence question without notes
