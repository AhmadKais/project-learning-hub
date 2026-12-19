"""The grid of the proposal: k x learning rate x L2, judged on validation only."""
from ml.callbacks import EarlyStopping
from ml.pca import PCA
from ml.softmax import SoftmaxClassifier
from ml.trainer import Trainer


def train_one(X, y, train, val, k, lr, lam, cfg, callbacks=()):
    """PCA on train, softmax on its coefficients. Returns (pca, model, history, stopper)."""
    pca = PCA(k, cfg.POWER_TOL, cfg.POWER_MAX_ITER).fit(X[train])
    Z = pca.coefficients(X)
    model = SoftmaxClassifier(y.max() + 1, lr, lam, cfg.BATCH, cfg.SEED)
    stopper = EarlyStopping(cfg.PATIENCE)
    history = Trainer(model, [stopper, *callbacks], cfg.EPOCHS).fit(Z[train], y[train], Z[val], y[val])
    return pca, model, history, stopper


def grid_search(X, y, train, val, cfg):
    """One row per setting, best validation accuracy first."""
    rows = []
    for k in cfg.K_GRID:
        for lr in cfg.LR_GRID:
            for lam in cfg.LAM_GRID:
                pca, model, history, stopper = train_one(X, y, train, val, k, lr, lam, cfg)
                Z = pca.coefficients(X[val])
                acc = float((model.predict(Z) == y[val]).mean())
                ce = float(model.cross_entropy(Z, y[val]))
                rows.append({"k": k, "lr": lr, "lam": lam, "val_acc": acc, "val_ce": ce, "epochs": len(history)})
    rows.sort(key=lambda r: (-r["val_acc"], r["val_ce"]))  # a tie is broken by the cross-entropy
    return rows
