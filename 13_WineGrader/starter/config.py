"""All the settings of WineGrader in one place."""
from pathlib import Path

ROOT = Path(__file__).parent
DATA_DIR = ROOT / "data"
RED_CSV = DATA_DIR / "winequality-red.csv"
WHITE_CSV = DATA_DIR / "winequality-white.csv"
REPORTS = ROOT / "reports"
BUNDLE_DIR = ROOT / "bundles" / "current"   # machine A writes here
SERVER_BUNDLE = ROOT / "bundles" / "server"  # machine B loads from here
TRAIN_DB = ROOT / "winegrader_training.db"
SERVER_DB = ROOT / "winegrader_server.db"
CERT = ROOT / "cert.pem"
KEY = ROOT / "key.pem"

FEATURES = ["fixed_acidity", "volatile_acidity", "citric_acid", "residual_sugar", "chlorides",
            "free_so2", "total_so2", "density", "ph", "sulphates", "alcohol", "is_red"]
RANGES = {"fixed_acidity": (0, 20), "volatile_acidity": (0, 2), "citric_acid": (0, 2),
          "residual_sugar": (0, 80), "chlorides": (0, 1), "free_so2": (0, 300),
          "total_so2": (0, 500), "density": (0.9, 1.1), "ph": (0, 14), "sulphates": (0, 3),
          "alcohol": (0, 20), "is_red": (0, 1)}
GRADES = ["low", "medium", "high"]          # quality 3-5, 6, 7-9
MAX_FILE = 5_000_000
OUTLIER_STD = 5

SEED = 42
OUTER_FOLDS = 5
INNER_FOLDS = 5
MODEL_VERSION = "wg-1.0"

# k-NN
KS = list(range(1, 32, 2))
PS = [1, 2]
ALPHAS = [0, 0.5, 1]
SCALINGS = ["zscore", "minmax"]
K_PATIENCE = 3                 # stop the k sweep after 3 k values without a better score
NEAR_BEST = 0.005              # within this of the best F1 -> choose the best high recall
FACTORS = [0, 0.5, 1.5, 2]
MIN_GAIN = 0.002
MAX_ROUNDS = 5
LEAF_SIZE = 16
SERVER_INDEX = "linear"        # chosen by the measurement in evaluate.py

# softmax and the network
HIDDEN = [16, 32, 64]
NET_LRS = [0.01, 0.05, 0.1]
DROPOUTS = [0, 0.2]
SOFTMAX_LR = 0.1
MOMENTUM = 0.9
BATCH = 64
EPOCHS = 200
NET_PATIENCE = 10
VAL_PART = 0.2

# server
HOST = "127.0.0.1"
PORT = 5090
DEPLOY_FROM = ["127.0.0.1"]    # the training station's address
MAX_LINE = 2_000_000           # a whole bundle fits in one deploy line
MAX_CLIENTS = 20
MAX_PER_SECOND = 20
TIMEOUT = 30
