"""All the settings of PhishGuard in one place."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA_CSV = ROOT / "data" / "phishing_urls.csv"
BUNDLE_DIR = ROOT / "bundle"
SERVER_DB = ROOT / "phishguard_server.db"
TRAINING_DB = ROOT / "phishguard_training.db"
CERT = ROOT / "cert.pem"
KEY = ROOT / "key.pem"

CODE_VERSION = "1.0"
SEED = 42
MAX_URL = 2048

# logistic regression (chosen with tune.py)
LR = 0.1
REG = 0.001
EPOCHS = 200
BATCH = 64
PATIENCE_STOP = 10
PATIENCE_LR = 5

# random forest (the comparison model)
N_TREES = 100
MAX_DEPTH = None  # no limit

PRECISION_FLOOR = 0.90

HOST = "127.0.0.1"
PORT = 5070
MAX_REQUEST = 64 * 1024
MAX_CLIENTS = 20
TIMEOUT = 30
DEPLOY_FROM = ["127.0.0.1"]   # the training station's address - deploy from anywhere else is refused
