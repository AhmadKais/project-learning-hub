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
    rng = np.random.default_rng(seed)
    fold = np.zeros(len(y), dtype=int)
    for c in (0, 1):
        idx = rng.permutation(np.where(y == c)[0])
        fold[idx] = np.arange(len(idx)) % k
    return [(np.where(fold != i)[0], np.where(fold == i)[0]) for i in range(k)]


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
        params = params or self.cfg["models"]
        vocab_size = vocab_size or self.cfg["features"]["vocab_size"]
        msgs = [parse(t) for t in texts]
        scores = {name: {m: [] for m in METRICS} for name in names}
        for k, (train, test) in enumerate(stratified_folds(y, self.folds)):
            fold = self.run_fold(msgs, y, train, test, names, params, vocab_size)
            for name in names:
                for m in METRICS:
                    scores[name][m].append(fold[name][m])
            if on_fold:
                on_fold(k + 1, fold)
        return {name: {m: [float(np.mean(v)), float(np.std(v))] for m, v in s.items()}
                for name, s in scores.items()}
