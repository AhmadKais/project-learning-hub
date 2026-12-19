"""Machine A: train both models, choose the threshold, measure, and build a bundle."""
from datetime import datetime

import numpy as np

from model.bundle import ModelBundle
from model.callbacks import Checkpoint, EarlyStopping, LossLogger
from model.comparator import ModelComparator
from model.data import load_messages, overlap, stratified_split
from model.email_parser import parse
from model.features import FeatureEngineer
from model.logreg import LogRegClassifier
from model.metrics import pr_curve, report, roc_curve
from model.naive_bayes import NBClassifier
from model.threshold import ThresholdSelector
from model.tokenizer import Tokenizer, load_stopwords


def make_model(name, params):
    if name == "naive_bayes":
        return NBClassifier(params["alpha"])
    return LogRegClassifier(params["lr"], params["lam"], params["epochs"], params["batch"])


def fit_model(model, X, y, Xv, yv, params, extra_callbacks=()):
    """Returns the loss history (empty for Naive Bayes: it only counts, no epochs)."""
    logger = LossLogger()
    callbacks = [EarlyStopping(params["patience"]), Checkpoint(), logger] + list(extra_callbacks)
    model.fit(X, y, Xv, yv, callbacks if model.name == "logreg" else ())
    return logger.history


def train_bundle(cfg, extra_texts=(), extra_labels=(), callbacks=(), cv=True):
    texts, y = load_messages(cfg["data"]["messages"])
    train, val, test = stratified_split(y, cfg["data"]["seed"])  # test stays locked
    if overlap(texts, train, test) or overlap(texts, val, test):
        raise ValueError("a message is in two parts")
    tokenizer = Tokenizer(load_stopwords(cfg["data"]["stopwords"]))
    msgs = [parse(t) for t in texts]
    held_out = {texts[i] for i in list(val) + list(test)}
    extra = [(parse(t), lab) for t, lab in zip(extra_texts, extra_labels) if t not in held_out]
    train_msgs = [msgs[i] for i in train] + [m for m, _ in extra]
    y_train = list(y[train]) + [lab for _, lab in extra]
    y_train = np.array(y_train)
    fe = FeatureEngineer(tokenizer, cfg["features"]["vocab_size"], cfg["features"]["ngram"])
    fe.fit(train_msgs)
    X, Xv = fe.transform(train_msgs), fe.transform([msgs[i] for i in val])
    params = cfg["models"]
    models, history, thresholds = {}, [], {}
    metrics = {"validation": {}, "pr_curve": {}, "roc_curve": {}}
    for name in ("naive_bayes", "logreg"):
        models[name] = make_model(name, params)
        h = fit_model(models[name], X, y_train, Xv, y[val], params, callbacks)
        history = h or history
        pv = models[name].predict_proba(Xv)
        thresholds[name] = ThresholdSelector(cfg["threshold"]["precision_floor"]).choose(y[val], pv)
        metrics["validation"][name] = report(y[val], pv, thresholds[name]["threshold"])
        metrics["pr_curve"][name] = pr_curve(y[val], pv)
        metrics["roc_curve"][name] = roc_curve(y[val], pv)
    metrics["history"] = history
    if cv:
        keep = np.array(sorted(list(train) + list(val)))
        metrics["cv"] = ModelComparator(cfg).cross_validate([texts[i] for i in keep], y[keep])
    main = params["main"]
    threshold = dict(thresholds[main], per_model={k: v["threshold"] for k, v in thresholds.items()})
    version = datetime.now().strftime("%Y-%m-%d-%H%M%S")
    info = {"n_samples": len(y_train), "n_feedback": len(extra),
            "sizes": [len(train), len(val), len(test)]}
    bundle = ModelBundle(fe, models["naive_bayes"], models["logreg"], threshold, metrics, version, main)
    return bundle, info
