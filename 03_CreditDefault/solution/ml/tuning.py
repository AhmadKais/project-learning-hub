"""Choose the settings on the validation customers: lr and lambda for the logistic, hidden and lr for the network."""
from ml.callbacks import EarlyStopping
from ml.metrics import auc
from ml.models import LogisticGD, SmallMLP
from ml.trainer import train


def fit_logistic(Z, y, Zv, yv, lr, lam, cfg, callbacks=(), pos_weight=1.0):
    stop = EarlyStopping(cfg.LOG_PATIENCE)
    model = train(LogisticGD(Z.shape[1], lam, pos_weight), Z, y, Zv, yv, lr, cfg.LOG_EPOCHS,
                  callbacks=[stop, *callbacks])
    return model, stop.best_epoch


def fit_network(Z, y, Zv, yv, hidden, lr, cfg, callbacks=(), pos_weight=1.0):
    stop = EarlyStopping(cfg.PATIENCE)
    net = SmallMLP(Z.shape[1], hidden, seed=cfg.SEED, pos_weight=pos_weight)
    model = train(net, Z, y, Zv, yv, lr, cfg.NET_EPOCHS, cfg.BATCH,
                  [stop, *callbacks], seed=cfg.SEED)
    return model, stop.best_epoch


def grid_logistic(Z, y, Zv, yv, cfg):
    rows = []
    for lr in cfg.LRS:
        for lam in cfg.LAMBDAS:
            model, epoch = fit_logistic(Z, y, Zv, yv, lr, lam, cfg)
            rows.append({"lr": lr, "lam": lam, "epoch": epoch, "val_auc": auc(yv, model.predict_proba(Zv))})
    return max(rows, key=lambda r: r["val_auc"]), rows


def grid_network(Z, y, Zv, yv, cfg):
    rows = []
    for hidden in cfg.HIDDEN:
        for lr in cfg.NET_LRS:
            model, epoch = fit_network(Z, y, Zv, yv, hidden, lr, cfg)
            rows.append({"hidden": hidden, "lr": lr, "epoch": epoch, "val_auc": auc(yv, model.predict_proba(Zv))})
    return max(rows, key=lambda r: r["val_auc"]), rows
