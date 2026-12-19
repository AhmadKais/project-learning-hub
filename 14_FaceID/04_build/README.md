# Build your project - the 7 stages

These are the 7 stages of the work plan in your proposal. Stage 6 is split into 6a (the model
bundle and the database) and 6b (the TLS server). Each page says what to read, what to write,
how to check it, and what goes into the book.

| Stage | Time (proposal) | What | Result to show |
|---|---|---|---|
| [1](stage_1.md) | 2 weeks | load the faces, prepare them, split per person | the 40 people, the split table |
| [2](stage_2.md) | 2 weeks | PCA with the Gram trick, power iteration | eigenfaces on the screen, gap to numpy < 1e-6 |
| [3](stage_3.md) | 2 weeks | softmax from scratch, the gradient, callbacks | learning curves, gradient check |
| [4](stage_4.md) | 2 weeks | tuning, strangers, the reject rule, per-person accuracy | the results table |
| [5](stage_5.md) | 2 weeks | the face cutter, the camera, adding people with consent | live identification on your computer |
| [6a](stage_6a.md) | 1 week | the model bundle, the database, passwords | a changed bundle is refused |
| [6b](stage_6b.md) | 2 weeks | the TLS server and the client | the whole system working (one computer is enough) |
| [7](stage_7.md) | 3 weeks | the windows, the final test, the book | submission |

## Getting started (once)

1. Copy the `starter/` folder to your own place (or your own git repo) and open it in VS Code.
2. Create the environment and download the faces:

```bash
python -m venv .venv
.venv\Scripts\activate          # Windows  (Linux/macOS: source .venv/bin/activate)
pip install -r requirements.txt
python download_data.py         # the 400 Olivetti photos (1.4 MB) + a few sample JPEGs
python -m pytest -q             # almost everything is red - that is normal
```

The dataset is NOT stored in the repository (only a few example pictures in the notebooks and
screenshots) - real people's faces are downloaded from the original
source (AT&T Laboratories Cambridge, through scikit-learn), and your own photos stay on your
computer.

3. Every empty function says `raise NotImplementedError("stage N")`. Do them stage by stage.
4. Stuck? [`06_solve/`](../06_solve/README.md) has every function: the problem, the test and the
   solution (hidden until you click).

## Rules for the whole project

- **Consent first.** No photo of a person without a signed consent form. Never photograph
  anyone "just to test".
- The server keeps the answer of an identification, never the image.
- `ml/` never imports tkinter, socket or sqlite3 (`tests/test_security.py` checks it).
- The mean face, the eigenfaces, the scale and the thresholds come from training and validation
  photos only. The test photos are opened once, in stage 7 (`evaluate.py`).
- No pickle anywhere: npy, npz and json with `allow_pickle=False`.
- Commit to git at the end of every working day.
