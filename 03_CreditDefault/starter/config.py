"""All the settings of CreditDefault in one place."""
from pathlib import Path

ROOT = Path(__file__).parent
DATA_CSV = ROOT / "data" / "credit_default.csv"
REPORTS = ROOT / "reports"
BUNDLE_DIR = ROOT / "bundles" / "current"    # machine A writes here
SERVER_BUNDLE = ROOT / "bundles" / "server"   # machine B loads from here
TRAIN_DB = ROOT / "creditdefault_training.db"
SERVER_DB = ROOT / "creditdefault_server.db"
CERT = ROOT / "cert.pem"
KEY = ROOT / "key.pem"

MONTHS = 6
PAY_COLS = ["PAY_0", "PAY_2", "PAY_3", "PAY_4", "PAY_5", "PAY_6"]   # the names in the UCI file (no PAY_1)
BILL_COLS = [f"BILL_AMT{i}" for i in range(1, 7)]
PAID_COLS = [f"PAY_AMT{i}" for i in range(1, 7)]
AMOUNT_COLS = ["LIMIT_BAL"] + BILL_COLS + PAID_COLS                 # signed log, then scaling
FIELDS = ["LIMIT_BAL", "SEX", "EDUCATION", "MARRIAGE", "AGE"] + PAY_COLS + BILL_COLS + PAID_COLS
EDUCATION = {1: "graduate school", 2: "university", 3: "high school"}   # 0, 4, 5, 6 -> other
MARRIAGE = {1: "married", 2: "single"}                                # 0, 3 -> other
SENSITIVE = ["SEX", "AGE", "MARRIAGE"]

TREND = True                   # add the 3 trend features (chosen on validation in evaluate.py)
USE_SENSITIVE = False          # sex, age, marriage out of the model (the fairness check in evaluate.py)
SEED = 42
PARTS = (0.70, 0.15, 0.15)     # train / validation / test, random

# logistic regression (the chosen values are first in train.py)
LR, LAMBDA, HIDDEN_SIZE, NET_LR = 1.0, 0.0, 8, 0.05
LRS = [0.5, 1.0, 2.0]
LAMBDAS = [0.0, 0.001, 0.01]
LOG_EPOCHS = 2000
LOG_PATIENCE = 30
# the small network
HIDDEN = [8, 16, 32]
NET_LRS = [0.01, 0.05]
BATCH = 64
NET_EPOCHS = 100
PATIENCE = 10

# the threshold: a call costs CALL_COST; a default nobody called about costs MISS_COST
# (the part of the debt that a call could have saved - not the whole debt)
CALL_COST = 10
MISS_COST = 50
RISK_LIST_PART = 0.10          # the agents see the top 10%
CLEARLY_BETTER = 0.01          # the network is the main model only if its validation AUC is this much higher
MODEL_VERSION = "cd-1.0"

# server
HOST = "127.0.0.1"
PORT = 5100
MAX_LINE = 8_000               # 8 KB for every message
MAX_MANAGER_LINE = 2_000_000     # a logged-in manager may send a bundle
MAX_CLIENTS = 20
MAX_PER_SECOND = 20
TIMEOUT = 10
TOKEN_MINUTES = 60
MAX_FAILS = 5
LOCK_MINUTES = 15
