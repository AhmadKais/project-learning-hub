# Run the whole project on one computer - step by step

Everything here was run on a clean copy of [`solution/`](../solution); the outputs are real.
Your own project (from `starter/`) runs the same way once its stages are done. One computer is
enough: the training station, the server and the entry station are programs in separate
terminals, each machine with its own database file.

## 0. Once: Python, the packages and the faces

Already made the `.venv` in the repo root ([`00_common/`](../../00_common/README.md))? Then just
activate it and go to the project folder - it has everything; skip `python -m venv`.

Python 3.10 or newer. In a terminal, in the project folder (`solution/` or your copy of
`starter/`):

```bash
python -m venv .venv
.venv\Scripts\activate              # Windows   (Linux/macOS: source .venv/bin/activate)
pip install -r requirements.txt     # numpy, opencv-python-headless, matplotlib, scikit-learn, pytest
python download_data.py             # the 400 Olivetti photos + 4 sample JPEGs in data/samples/
python -m pytest -q                 # 74 passed (73 without the faces; your starter: red until you fill the stages)
```

The faces are not in the repository (personal data) - `download_data.py` gets them. Every new
terminal: go to the project folder and activate `.venv` again.

## 1. Choose the settings (optional, stage 4)

```bash
python tune.py               # about 35 seconds
```

```
   k     lr    lam  val acc  val CE  epochs
  ...
best: k=50 lr=1.0 lam=0.01  (34 s)
```

`config.py` already has these values.

## 2. Train (machine A)

```bash
python add_user.py admin admin training     # the training station's admin (asks for a password, 8+ characters)
python train.py                             # about 2 seconds
```

```
40 people, k=50, 64 epochs (best 34), 1.3 s
validation accuracy 0.938
t_face 0.0494   t_prob 0.369
strangers, validation: known accepted 0.90, rejected 0.86
strangers, test:       known accepted 0.88, rejected 0.96
saved .../bundles/current
```

## 3. The closed test (machine A, once at the end)

```bash
python evaluate.py           # about 5 seconds
```

```
model fid-1.0-20261219-174826: 40 people, k=50, 80 test photos

test accuracy (softmax, ours)                       0.938   target >= 0.88      OK
   1-NN in PCA space 0.925 · 1-NN on raw pixels 0.925 · random 0.025 · sklearn LogisticRegression 0.938
   hardest people: person_13 0%, person_01 50%, person_16 50%, person_32 50%
strangers rejected (5 never-seen people)             0.96   target >= 0.80      OK
known accepted (same experiment)                     0.88   target >= 0.85      OK
not a face (40 noise + 20 ramps)                     1.00   target rejected     OK
   the reconstruction error alone would reject 0.67 (it misses the smooth ramps)
time for one identification                       16.4 ms   target < 200 ms     OK
   power iteration vs numpy.linalg.eigh: largest relative gap 8.1e-16
```

Before `train.py`: `no model yet - run train.py first`.

## 4. Once: the certificate and the users (machine B)

```bash
python make_cert.py
python add_user.py admin admin              # who may deploy (asks for the password)
python add_user.py ana operator             # the entry station's user
```

```
wrote .../cert.pem and .../key.pem
added admin as admin in faceid_server.db
added ana as operator in faceid_server.db
```

A short password: `at least 8 characters`; a name that exists: `ana already exists - choose
another name`. `cert.pem` is public; `key.pem` is the server's secret - never copy it, never put
it in git. "openssl not found" on Windows: add `C:\Program Files\Git\usr\bin` to PATH, or use Git
Bash.

## 5. Start the server (machine B) - terminal 1

```bash
python run_server.py
```

```
FaceID server on 127.0.0.1:5080 (TLS), model: none - deploy one
```

Without a certificate: `no certificate - run: python make_cert.py`.

## 6. Deploy (machine A -> B) - terminal 2

```bash
python deploy.py admin       # asks for the password
```

```
deployed fid-1.0-20261219-174826
```

A wrong password: `deploy failed: unauthorized: wrong name or password`; an operator:
`deploy failed: unauthorized: only an admin can deploy`; before `train.py`: `no bundle to send -
run train.py first`.

## 7. The entry station - terminal 2 (or 3)

```bash
python run_camera.py
```

Log in as `ana`. A wrong password: "could not log in: unauthorized: wrong name or password"; 5
wrong tries in a row lock the name for 15 minutes.

- **Load file...** -> `data/samples/person_07_test.jpg` -> **person_07**, "confidence 0.94 (needs
  0.37), reconstruction error 0.0094 (a face is under 0.0494)", and the face rebuilt from 50
  numbers.
- `person_01_test.jpg` -> **Unknown person** (confidence 0.15 - under 0.37, so the model does
  not guess).
- `gradient.jpg` or `noise.jpg` -> **Not a face**, "no face was found - please take the photo
  again".
- **Take photo** with a camera: the live picture is on the left; the photo is sent the same way.
  Without a camera: "no camera - use Load file".
- A file that is not a .jpg: "only JPEG files (.jpg) can be sent".

## 8. The training station - terminal 3

```bash
python run_trainer.py        # log in with the admin of step 2
```

- **People**: the 40 Olivetti people. Add a person: a name, tick "the consent form is signed"
  (before that the photo buttons are disabled), then **Choose 10 photos...** or **Take 10
  photos**. Not 10 photos: "exactly 10 photos are needed, got 1".
- **Train**: k, lr and lam; the loss and accuracy draw live; at the end "41 people, 61 epochs
  (best 31), validation accuracy 0.915, strangers rejected 90%, known accepted 90%" and the best
  result per k.
- **Deploy** (in the Train tab): the server, the admin and the password -> "the server now uses
  fid-1.0-...".
- **Eigenfaces**: the mean face, the first 16 eigenfaces and the variance kept.

Your own face, from the command line instead: [`ADD_YOUR_PHOTOS.md`](../ADD_YOUR_PHOTOS.md)
(`add_person.py`, `train.py`, `deploy.py`, `check_own.py`).

## 9. Stop

Close the windows; Ctrl+C in the server's terminal. On Windows, if Ctrl+C does nothing (the server
is waiting for a client), close that terminal window - or press Ctrl+Break.

## A 5-minute demo for the examiner

1. `python evaluate.py`: the targets, the baselines, power iteration against numpy.
2. `python run_server.py`, `python deploy.py admin`.
3. `python run_camera.py`: a known face, an unknown face, a picture that is not a face.
4. `python run_trainer.py`: the consent tick, train with the live curves, the eigenfaces.

## When something goes wrong

| You see | Why | Do |
|---|---|---|
| `FileNotFoundError ... faces.npz` | the faces were not downloaded | `python download_data.py` (needs the internet once) |
| `no model yet - run train.py first` | no bundle yet | step 2 |
| `no bundle to send - run train.py first` | `deploy.py` before `train.py` | step 2 |
| `no certificate - run: python make_cert.py` | no `cert.pem` yet | step 4 |
| `openssl not found` | Windows without Git's tools on PATH | add `C:\Program Files\Git\usr\bin` to PATH, or use Git Bash |
| `offline: cannot reach the server` | the server is not running (or another program uses port 5080) | step 5 |
| `[Errno 98] Address already in use` / `[WinError 10048]` | a server is already running | stop the old one, or change `PORT` in `config.py` |
| `... CERTIFICATE_VERIFY_FAILED ...` | the client's `cert.pem` is not the server's | use the same `cert.pem` as the running server; restart the server after `make_cert.py` |
| `wrong name or password` | a typo, or the user is in the other database | `add_user.py NAME ROLE` (server) or `... training` (training station) |
| `too many failed tries - wait 15 minutes` | 5 wrong passwords in a row | wait, or use another user |
| `no_model: no model is deployed yet` | nothing deployed | step 6 |
| the training station refuses a correct password | the user is not an admin of the training database | `python add_user.py admin admin training` |
| `running scripts is disabled on this system` (Windows, at `activate`) | PowerShell blocks scripts | run once `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`, or use a Command Prompt terminal |
| `python` opens the Microsoft Store (Windows) | Python is not on PATH | reinstall Python with "Add Python to PATH", or type `py` instead of `python` |
| Ctrl+C does not stop the server (Windows) | it is waiting for a client | close that terminal window, or press Ctrl+Break |
| `ModuleNotFoundError: No module named 'cv2'` | `.venv` is not active | activate it (step 0) |
| `NotImplementedError: stage 3` | a function of your starter is still empty | do that stage |
