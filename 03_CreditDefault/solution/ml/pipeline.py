"""The training station's steps in one place, used by train.py, evaluate.py and the window."""
from ml.loader import read_customers
from ml.metrics import auc
from ml.preprocess import Preprocessor, split
from ml.threshold import ThresholdPicker
from ml.tuning import fit_logistic, fit_network


class Data:
    def __init__(self, cfg):
        self.ids, self.X, self.y, self.errors = read_customers(cfg.DATA_CSV, cfg.FIELDS)
        self.train, self.val, self.test = split(len(self.y), cfg.PARTS, cfg.SEED)

    def features(self, cfg, trend, sensitive):
        """Fit the preprocessor on the training customers, then turn everybody into numbers."""
        pre = Preprocessor(cfg, trend, sensitive).fit(self.X[self.train])
        return pre, pre.transform(self.X)


def train_both(data, cfg, settings, log_callbacks=(), net_callbacks=()):
    """settings: trend, sensitive, lr, lam, hidden, net_lr. Returns everything the bundle needs."""
    pre, Z = data.features(cfg, settings["trend"], settings["sensitive"])
    y, tr, va = data.y, data.train, data.val
    logistic, log_epoch = fit_logistic(Z[tr], y[tr], Z[va], y[va], settings["lr"], settings["lam"], cfg, log_callbacks)
    network, net_epoch = fit_network(Z[tr], y[tr], Z[va], y[va], settings["hidden"], settings["net_lr"], cfg,
                                     net_callbacks)
    val = {"logistic": auc(y[va], logistic.predict_proba(Z[va])), "network": auc(y[va], network.predict_proba(Z[va]))}
    main = "network" if val["network"] >= val["logistic"] + cfg.CLEARLY_BETTER else "logistic"
    model = network if main == "network" else logistic
    threshold = ThresholdPicker(cfg.CALL_COST, cfg.MISS_COST).pick(y[va], model.predict_proba(Z[va]))
    return {"pre": pre, "Z": Z, "logistic": logistic, "network": network, "main": main, "threshold": threshold,
            "val": val, "epochs": {"logistic": log_epoch, "network": net_epoch}}


def default_settings(cfg):
    return {"trend": cfg.TREND, "sensitive": cfg.USE_SENSITIVE, "lr": cfg.LR, "lam": cfg.LAMBDA,
            "hidden": cfg.HIDDEN_SIZE, "net_lr": cfg.NET_LR}
