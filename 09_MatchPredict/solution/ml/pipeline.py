"""The training station's steps in one place, used by train.py, evaluate.py and the window."""
import numpy as np

from ml.elo import EloRater
from ml.matches import continents, load_matches, split_years
from ml.models import EloDrawModel, EloSoftmaxModel, FrequencyModel


class Data:
    def __init__(self, cfg, until=None):
        self.matches, self.errors = load_matches(cfg.MATCHES_CSV, cfg.RENAMES)
        if until:
            self.matches = [m for m in self.matches if m.date < until]
        self.y = np.array([m.outcome for m in self.matches])
        self.train, self.val, self.test = split_years(self.matches, cfg.FIRST_YEAR, cfg.TRAIN_END, cfg.VAL_END)
        self.continents = continents(self.matches)


def importance_of(name, cfg):
    return cfg.IMPORTANCE if name == "K by importance" else None


def train_model(data, k, h, importance, lr, cfg, callbacks=(), history=None):
    """Elo over ALL the matches in time order, then softmax on the training years."""
    rater = EloRater(k, h, cfg.START_RATING, importance)
    d = np.array(rater.run(data.matches, history))
    tr, va = data.train, data.val
    model = EloSoftmaxModel(lr, cfg.EPOCHS, cfg.PATIENCE, callbacks).fit(d[tr], data.y[tr], d[va], data.y[va])
    return rater, model, d


def all_models(data, d, model):
    """The two baselines and our model, fitted on the training years."""
    y, tr = data.y, data.train
    return {"frequencies": FrequencyModel().fit(d[tr], y[tr]),
            "elo + fixed draw": EloDrawModel().fit(d[tr], y[tr]),
            "elo + softmax": model}
