"""Two checks from the proposal: random split vs. time split, and each hotel alone."""
from ml.dataset import load_bookings
from ml.encoder import Encoder
from ml.evaluator import auc, metrics
from ml.leak_check import drop_leaks
from ml.models import LogisticGD
from ml.time_split import TimeSplit, random_indexes
from ml.trainer import Trainer


def by_hotel(test_table, y, p):
    """AUC and cancel rate of every hotel on its own."""
    out = {}
    for hotel in sorted(test_table["hotel"].unique()):
        m = (test_table["hotel"] == hotel).values
        out[hotel] = {"n": int(m.sum()), "auc": auc(y[m], p[m]), "rate": float(y[m].mean())}
    return out


def logistic_score(df, y, parts, epochs=10):
    tr, va, te = parts
    enc = Encoder().fit(df.iloc[tr])
    X, Xv, Xt = [enc.transform(df.iloc[i]) for i in (tr, va, te)]
    model = Trainer(LogisticGD(X.shape[1]), lr=0.05, epochs=epochs).fit(X, y[tr], Xv, y[va])
    return metrics(y[te], model.predict_proba(Xt))


def random_vs_time(csv_path, epochs=10):
    """The same logistic model measured with a random split and with the split by time."""
    df, y = load_bookings(csv_path)
    df = drop_leaks(df)
    return {"random": logistic_score(df, y, random_indexes(len(y)), epochs),
            "time": logistic_score(df, y, TimeSplit().indexes(df), epochs)}
