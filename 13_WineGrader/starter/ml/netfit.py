"""The training loop shared by softmax and the network: batches, SGD with momentum, callbacks."""
import numpy as np

from ml.callbacks import Checkpoint, EarlyStopping, HistoryLogger
from ml.scores import macro_f1


def softmax(z):
    raise NotImplementedError("stage 6b")


def class_weights(y, classes=3):
    raise NotImplementedError("stage 6b")


def weighted_ce(P, y, cw):
    raise NotImplementedError("stage 6b")


def output_grad(P, y, cw):
    """d loss / d scores for softmax + weighted cross-entropy: cw[y] * (P - Y) / n."""
    raise NotImplementedError("stage 6b")


def sgd_step(params, grads, velocity, lr, momentum):
    raise NotImplementedError("stage 6b")


def train_net(net, X, y, Xv, yv, lr, cfg, callbacks=(), seed=0):
    rng = np.random.default_rng(seed)
    cw = class_weights(y)
    velocity = [np.zeros_like(p) for p in net.params()]
    best = Checkpoint("val_loss", "min")
    log = HistoryLogger()
    callbacks = [best, log, EarlyStopping("val_loss", "min", cfg.NET_PATIENCE), *callbacks]
    for epoch in range(1, cfg.EPOCHS + 1):
        order = rng.permutation(len(X))
        for start in range(0, len(X), cfg.BATCH):
            rows = order[start:start + cfg.BATCH]
            P = net.forward(X[rows], train=True)
            sgd_step(net.params(), net.backward(P, y[rows], cw), velocity, lr, cfg.MOMENTUM)
        Pv = net.forward(Xv)
        logs = {"train_loss": weighted_ce(net.forward(X), y, cw), "val_loss": weighted_ce(Pv, yv, cw),
                "val_f1": macro_f1(yv, Pv.argmax(axis=1)), "state": [p.copy() for p in net.params()]}
        for cb in callbacks:
            cb.on_end(epoch, logs)
        if any(cb.stop for cb in callbacks):
            break
    for p, saved in zip(net.params(), best.state):
        p[...] = saved                       # back to the best epoch
    return log.rows, best.best_step
