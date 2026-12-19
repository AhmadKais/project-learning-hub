"""The grid of the proposal: k x learning rate x L2, judged on validation only."""
from ml.callbacks import EarlyStopping
from ml.pca import PCA
from ml.softmax import SoftmaxClassifier
from ml.trainer import Trainer


def train_one(X, y, train, val, k, lr, lam, cfg, callbacks=()):
    """PCA on train, softmax on its coefficients. Returns (pca, model, history, stopper)."""
    raise NotImplementedError("stage 4")


def grid_search(X, y, train, val, cfg):
    """One row per setting, best validation accuracy first."""
    raise NotImplementedError("stage 4")
