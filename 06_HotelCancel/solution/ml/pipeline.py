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
    return ((df["deposit_type"] == "Non Refund") | (df["lead_time"] > 100)).values * 1.0


def prepare(csv_path, min_count=500):
    df, y = load_bookings(csv_path)
    df = drop_leaks(df)
    (tr, ytr), (va, yva), (te, yte) = TimeSplit().split(df, y)
    enc = Encoder(min_count).fit(tr)
    return enc, (tr, ytr), (va, yva), (te, yte)


def train_run(csv_path, kind="logistic", hidden=32, lr=0.05, lam=1e-4, epochs=40,
              batch=128, patience=8, room_price=100, compensation=300, callbacks=None):
    enc, (tr, ytr), (va, yva), (te, yte) = prepare(csv_path)
    X, Xv, Xt = enc.transform(tr), enc.transform(va), enc.transform(te)
    model = make_model(kind, X.shape[1], hidden, lam)
    stopper = EarlyStopping(patience)
    history = HistoryLogger()
    Trainer(model, lr, epochs, batch, [stopper, history] + (callbacks or [])).fit(X, ytr, Xv, yva)
    t, costs = best_threshold(yva, model.predict_proba(Xv), room_price, compensation)
    pt = model.predict_proba(Xt)
    result = {"kind": kind, "hidden": hidden, "lr": lr, "lam": lam,
              "best_epoch": stopper.best_epoch, "threshold": t, "costs": costs,
              "test": metrics(yte, pt), "test_at_t": metrics(yte, pt, t),
              "rule": metrics(yte, simple_rule(te)), "nobody": float((yte == 0).mean()),
              "history": history.history, "sizes": [len(ytr), len(yva), len(yte)],
              "by_hotel": by_hotel(te, yte, pt)}
    info = {"kind": kind, "test_auc": result["test"]["auc"], "features": X.shape[1]}
    return Bundle(model, enc, t, info), result
