"""The whole training of machine A: data, tuning result, strangers, thresholds, bundle."""
import time

import numpy as np

from ml import dataset
from ml.bundle import Bundle
from ml.evaluator import accuracy, rejection_rates
from ml.reject import RejectRule, choose_t_face, choose_t_prob
from ml.tuning import train_one


def load_all(cfg, allowed=None):
    """Olivetti + the consented people that the database allows (None = all on disk)."""
    X, names = dataset.load_olivetti(cfg.OLIVETTI)
    if cfg.CONSENTED.exists():
        Xc, nc = dataset.load_consented(cfg.CONSENTED)
        keep = [i for i, n in enumerate(nc) if allowed is None or n in allowed]
        if keep:
            X = np.vstack([X, Xc[keep]])
            names = names + [nc[i] for i in keep]
    return X, names


def strangers(X, names, cfg, k, lr, lam):
    """Train WITHOUT 10 people. Choose t_prob on 5 of them, measure on the other 5."""
    s_val, s_test = dataset.choose_strangers(names, cfg.STRANGERS_VAL, cfg.STRANGERS_TEST, cfg.SEED)
    known = sorted(set(names) - set(s_val) - set(s_test))
    y = dataset.labels(names, known)
    train, val, test = dataset.split_per_person(names, cfg.SEED, cfg.SPLIT)
    train, val, test = train[y[train] >= 0], val[y[val] >= 0], test[y[test] >= 0]
    pca, model, _, _ = train_one(X, y, train, val, k, lr, lam, cfg)
    pmax = model.predict_proba(pca.coefficients(X)).max(axis=1)
    sv, st = dataset.rows_of(names, s_val), dataset.rows_of(names, s_test)
    t_prob = choose_t_prob(pmax[val], pmax[sv], cfg.MIN_KNOWN_ACCEPTED)
    acc_val, rej_val = rejection_rates(pmax[val], pmax[sv], t_prob)
    acc_test, rej_test = rejection_rates(pmax[test], pmax[st], t_prob)
    return {"t_prob": t_prob, "known_accepted_val": acc_val, "strangers_rejected_val": rej_val,
            "known_accepted": acc_test, "strangers_rejected": rej_test,
            "strangers_val": s_val, "strangers_test": s_test, "pmax_known": pmax[test].tolist(),
            "pmax_strangers": pmax[st].tolist()}


def train_final(X, names, cfg, k, lr, lam, callbacks=()):
    """The model that is deployed: all the people, thresholds from the stranger test."""
    people = sorted(set(names))
    y = dataset.labels(names, people)
    train, val, test = dataset.split_per_person(names, cfg.SEED, cfg.SPLIT)
    start = time.time()
    pca, model, history, stopper = train_one(X, y, train, val, k, lr, lam, cfg, callbacks)
    s = strangers(X, names, cfg, k, lr, lam)
    rule = RejectRule(choose_t_face(pca.recon_error(X[val]), cfg.FACE_ERROR_FACTOR), s["t_prob"])
    Z = pca.coefficients(X)
    version = cfg.MODEL_VERSION + time.strftime("-%Y%m%d-%H%M%S")   # new for every training
    meta = {"version": version, "k": k, "lr": lr, "lam": lam, "people": len(people),
            "val_acc": accuracy(y[val], model.predict(Z[val])), "best_epoch": stopper.best_epoch,
            "seconds": round(time.time() - start, 1), "created_at": time.strftime("%Y-%m-%d %H:%M")}
    bundle = Bundle(pca, model, rule, people, meta)
    return bundle, history, s, (y, train, val, test)
