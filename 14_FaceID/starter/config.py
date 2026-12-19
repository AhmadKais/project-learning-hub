"""All the settings of FaceID in one place."""
from pathlib import Path

HERE = Path(__file__).parent
DATA_DIR = HERE / "data"
OLIVETTI = DATA_DIR / "olivetti" / "faces.npz"
CONSENTED = DATA_DIR / "consented"
SAMPLES = DATA_DIR / "samples"
BUNDLE_DIR = HERE / "bundles" / "current"   # machine A writes here
SERVER_BUNDLE = HERE / "bundles" / "server"  # machine B loads from here (filled by deploy)
TRAIN_DB = HERE / "faceid_training.db"
SERVER_DB = HERE / "faceid_server.db"
CERT = HERE / "cert.pem"
KEY = HERE / "key.pem"

SEED = 42
SIZE = 64
SPLIT = (6, 2, 2)              # train / validation / test photos per person
MODEL_VERSION = "fid-1.0"

# PCA and power iteration
K = 50
POWER_TOL = 1e-10
POWER_MAX_ITER = 2000

# softmax (the values tune.py chose)
LR = 1.0
LAM = 0.01
EPOCHS = 500
BATCH = 60
PATIENCE = 30

# the grid of the proposal
K_GRID = [20, 50, 100]
LR_GRID = [0.01, 0.1, 1.0]
LAM_GRID = [0.0, 0.001, 0.01]

# strangers: people kept out of training to choose and test the thresholds
STRANGERS_VAL = 5
STRANGERS_TEST = 5
MIN_KNOWN_ACCEPTED = 0.90      # on validation, when choosing t_prob
FACE_ERROR_FACTOR = 2.0        # t_face = 2 x the largest validation error

# server
HOST = "127.0.0.1"
PORT = 5080
MAX_IMAGE = 2 * 1024 * 1024    # 2 MB JPEG
MAX_LINE = 3 * 1024 * 1024     # the JPEG in base64 + the JSON around it
TIMEOUT = 10
MAX_CLIENTS = 20
MAX_FAILS = 5                  # wrong passwords in a row ...
LOCK_MINUTES = 15              # ... lock the name for this long
