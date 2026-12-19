"""One training loop for both models: full batch for the logistic, mini-batches for the network."""
import numpy as np

from ml.metrics import auc


def train(model, X, y, Xv, yv, lr, epochs, batch=None, callbacks=(), seed=0):
    raise NotImplementedError("stage 3")
