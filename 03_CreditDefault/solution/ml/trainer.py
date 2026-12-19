"""One training loop for both models: full batch for the logistic, mini-batches for the network."""
import numpy as np

from ml.metrics import auc


def train(model, X, y, Xv, yv, lr, epochs, batch=None, callbacks=(), seed=0):
    rng = np.random.default_rng(seed)
    for epoch in range(1, epochs + 1):
        order = rng.permutation(len(y)) if batch else [np.arange(len(y))]
        chunks = [order[i:i + batch] for i in range(0, len(y), batch)] if batch else order
        for rows in chunks:
            model.backward(X[rows], y[rows])
            model.step(lr)
        logs = {"train_loss": model.loss(X, y), "val_loss": model.loss(Xv, yv),
                "train_auc": auc(y, model.predict_proba(X)), "val_auc": auc(yv, model.predict_proba(Xv))}
        for cb in callbacks:
            cb.on_epoch_end(epoch, logs, model)
        if any(cb.stop for cb in callbacks):
            break
    for cb in callbacks:
        if hasattr(cb, "restore"):
            cb.restore(model)
    return model
