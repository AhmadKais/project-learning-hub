"""All the settings of MatchPredict in one place."""
from pathlib import Path

ROOT = Path(__file__).parent
MATCHES_CSV = ROOT / "data" / "results.csv"
REPORTS = ROOT / "reports"
BUNDLE_DIR = ROOT / "bundles" / "current"    # machine A writes here
SERVER_BUNDLE = ROOT / "bundles" / "server"   # machine B loads from here
TRAIN_DB = ROOT / "matchpredict_training.db"
SERVER_DB = ROOT / "matchpredict_server.db"
CERT = ROOT / "cert.pem"
KEY = ROOT / "key.pem"

# old states -> the team that carries their results today
RENAMES = {"Yugoslavia": "Serbia", "Serbia and Montenegro": "Serbia", "Czechoslovakia": "Czech Republic"}
OUTCOMES = ["home", "draw", "away"]

# time split: features only from the past, model years only from 1995
FIRST_YEAR = 1995
TRAIN_END = 2015              # train 1995-2015
VAL_END = 2019                # validation 2016-2019, test 2020 onward
START_RATING = 1500

# Elo
KS = [20, 30, 40, 60, 80]
HS = [0, 50, 100, 150]
IMPORTANCE = {"FIFA World Cup": 1.5, "continental": 1.25, "qualification": 1.0, "Friendly": 0.5, "other": 0.75}

# softmax
LRS = [0.1, 0.3, 1.0]
EPOCHS = 3000
PATIENCE = 50
MODEL_VERSION = "mp-1.0"

# tournament simulation
SIM_RUNS = 10_000
MAX_SIM_RUNS = 50_000
SEED = 42

# server
HOST = "127.0.0.1"
PORT = 5095
MAX_LINE = 8_000              # 8 KB for every message
MAX_ADMIN_LINE = 2_000_000    # a logged-in admin may send a bundle
MAX_CLIENTS = 20
MAX_PER_SECOND = 20
TIMEOUT = 10
TOKEN_MINUTES = 60
MAX_FAILS = 5
LOCK_MINUTES = 15
