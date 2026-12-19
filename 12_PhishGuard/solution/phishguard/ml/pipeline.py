"""Machine A: data -> features -> both models -> threshold -> bundle. The test part stays closed."""
from datetime import date, datetime

from phishguard.ml.bundle import Bundle
from phishguard.ml.callbacks import Checkpoint, EarlyStopping, ReduceLR
from phishguard.ml.dataset import domain_split, load_urls, shared_domains
from phishguard.ml.evaluator import auc, choose_threshold, metrics, pr_curve
from phishguard.ml.extractor import FeatureExtractor
from phishguard.ml.forest import RandomForestModel
from phishguard.ml.logistic import LogisticRegression
from phishguard.ml.scaler import Scaler
from phishguard.ml.trainer import Trainer


def prepare(cfg):
    df = load_urls(cfg.DATA_CSV)
    train, val, test = domain_split(df, cfg.SEED)
    if shared_domains(df, train, test) or shared_domains(df, val, test):
        raise ValueError("a domain is in two parts - the result would be a lie")
    X = FeatureExtractor().matrix(df["url"])
    return df, X, df["label"].values, (train, val, test)


def train_all(cfg, on_epoch=None):
    df, X, y, (train, val, test) = prepare(cfg)
    scaler = Scaler().fit(X[train])
    Z = scaler.transform(X)
    model = LogisticRegression(cfg.LR, cfg.REG)
    checkpoint = Checkpoint()
    callbacks = [checkpoint, EarlyStopping(cfg.PATIENCE_STOP), ReduceLR(cfg.PATIENCE_LR)]
    if on_epoch:
        callbacks.append(type("Live", (), {"on_epoch_end": lambda s, t, e, logs: on_epoch(logs),
                                            "on_train_end": lambda s, t: None})())
    trainer = Trainer(model, callbacks, cfg.EPOCHS, cfg.BATCH)
    trainer.fit(Z[train], y[train], Z[val], y[val])
    forest = RandomForestModel(cfg.N_TREES, cfg.MAX_DEPTH).fit(Z[train], y[train])
    result = {"sizes": [len(train), len(val), len(test)], "history": trainer.history,
              "best_epoch": checkpoint.best_epoch, "duration": trainer.duration, "models": {}}
    for name, m in [("logistic_regression", model), ("random_forest", forest)]:
        pv = m.predict_proba(Z[val])
        t = choose_threshold(y[val], pv, cfg.PRECISION_FLOOR)
        result["models"][name] = {"threshold": t, "val": metrics(y[val], pv, t),
                                  "val_auc": auc(y[val], pv), "pr_curve": pr_curve(y[val], pv)}
    version = "pg-" + datetime.now().strftime("%Y%m%d-%H%M%S")
    meta = {"version": version, "trained_at": date.today().isoformat(),
            "code_version": cfg.CODE_VERSION, "n_train": len(train),
            "val": result["models"]["logistic_regression"]["val"]}
    bundle = Bundle(model, scaler, result["models"]["logistic_regression"]["threshold"], meta)
    return bundle, forest, result, df, (train, val, test)


def evaluate_test(bundle, forest, X, y, test, forest_threshold):
    """Opened ONCE, at the end: the final numbers of both models."""
    Z = bundle.scaler.transform(X[test])
    out = {}
    for name, model, t in [("logistic_regression", bundle.model, bundle.threshold),
                           ("random_forest", forest, forest_threshold)]:
        p = model.predict_proba(Z)
        out[name] = dict(metrics(y[test], p, t), auc=auc(y[test], p), threshold=t)
    return out
