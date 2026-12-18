"""Compare the two models with 5-fold cross-validation: mean and std of every metric."""
import numpy as np

from model.data import stratified_split
from model.email_parser import parse
from model.features import FeatureEngineer
from model.metrics import report
from model.threshold import ThresholdSelector
from model.tokenizer import Tokenizer, load_stopwords

METRICS = ["precision", "recall", "f1", "auc"]


def stratified_folds(y, k=5, seed=42):
    """k parts with the same share of spam; each part is the test once."""
    raise NotImplementedError("stage 6")


class ModelComparator:
    def __init__(self, cfg, folds=5):
        self.cfg = cfg
        self.folds = folds
        self.tokenizer = Tokenizer(load_stopwords(cfg["data"]["stopwords"]))

    def run_fold(self, msgs, y, train, test, names, params, vocab_size):
        from model.training import fit_model, make_model
        inner_tr, inner_va, _ = stratified_split(y[train], 0, parts=(0.85, 0.15))
        tr, va = train[inner_tr], train[inner_va]
        fe = FeatureEngineer(self.tokenizer, vocab_size, self.cfg["features"]["ngram"])
        fe.fit([msgs[i] for i in tr])
        X, Xv, Xt = [fe.transform([msgs[i] for i in part]) for part in (tr, va, test)]
        out = {}
        for name in names:
            model = make_model(name, params)
            fit_model(model, X, y[tr], Xv, y[va], params)
            t = ThresholdSelector(self.cfg["threshold"]["precision_floor"]).choose(
                y[va], model.predict_proba(Xv))["threshold"]
            out[name] = report(y[test], model.predict_proba(Xt), t)
        return out

    def cross_validate(self, texts, y, names=("naive_bayes", "logreg"), params=None,
                       vocab_size=None, on_fold=None):
        raise NotImplementedError("stage 6")
