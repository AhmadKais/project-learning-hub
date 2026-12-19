"""Save the model, the encoder and the threshold together, with a sha256 checksum."""
import hashlib
import json
from pathlib import Path

import numpy as np

from ml.encoder import Encoder
from ml.models import make_model


class BundleError(Exception):
    pass


class Bundle:
    def __init__(self, model, encoder, threshold=0.5, info=None):
        self.model = model
        self.encoder = encoder
        self.threshold = threshold
        self.info = info or {}

    @staticmethod
    def sha256(folder):
        raise NotImplementedError("stage 6a")

    def save(self, folder):
        raise NotImplementedError("stage 6a")

    @staticmethod
    def load(folder):
        raise NotImplementedError("stage 6a")
