"""Choose K, H (and importance by match kind), then the learning rate - all on the validation years."""
import numpy as np

from ml.elo import EloRater
from ml.evaluator import log_loss
from ml.models import EloSoftmaxModel


def gaps(matches, k, h, start, importance=None):
    return np.array(EloRater(k, h, start, importance).run(matches))


def val_loss(d, y, train, val, lr, cfg):
    model = EloSoftmaxModel(lr, cfg.EPOCHS, cfg.PATIENCE).fit(d[train], y[train], d[val], y[val])
    return log_loss(model.predict_proba(d[val]), y[val])


def grid_elo(matches, y, train, val, cfg, lr=1.0):
    table = []
    for imp_name, imp in [("same K", None), ("K by importance", cfg.IMPORTANCE)]:
        for k in cfg.KS:
            for h in cfg.HS:
                d = gaps(matches, k, h, cfg.START_RATING, imp)
                table.append({"k": k, "h": h, "importance": imp_name,
                              "val_loss": val_loss(d, y, train, val, lr, cfg)})
    return min(table, key=lambda r: r["val_loss"]), table


def grid_lr(d, y, train, val, cfg):
    rows = [{"lr": lr, "val_loss": val_loss(d, y, train, val, lr, cfg)} for lr in cfg.LRS]
    return min(rows, key=lambda r: r["val_loss"]), rows
