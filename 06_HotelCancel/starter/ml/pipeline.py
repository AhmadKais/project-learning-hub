"""The whole training run: leaks, time split, encoder, model, threshold."""
from ml.bundle import Bundle
from ml.callbacks import EarlyStopping, HistoryLogger
from ml.compare import by_hotel
from ml.dataset import load_bookings
from ml.encoder import Encoder
from ml.evaluator import best_threshold, metrics
from ml.leak_check import drop_leaks
from ml.models import make_model
from ml.time_split import TimeSplit
from ml.trainer import Trainer


def simple_rule(df):
    """Baseline: non-refundable deposit or booked more than 100 days ahead."""
    raise NotImplementedError("stage 5")


def prepare(csv_path, min_count=500):
    raise NotImplementedError("stage 5")


def train_run(csv_path, kind="logistic", hidden=32, lr=0.05, lam=1e-4, epochs=40,
              batch=128, patience=8, room_price=100, compensation=300, callbacks=None):
    raise NotImplementedError("stage 5")
