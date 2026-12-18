"""The model bundle: model.json, features.json, scaler.json, meta.json - checked with sha256."""
import hashlib
import json
from pathlib import Path

from phishguard.ml.extractor import FEATURE_NAMES
from phishguard.ml.logistic import LogisticRegression
from phishguard.ml.scaler import Scaler

FILES = ["model.json", "features.json", "scaler.json"]


class BundleError(Exception):
    pass


def digest(files):
    raise NotImplementedError("stage 6")


class Bundle:
    def __init__(self, model, scaler, threshold, meta):
        self.model = model
        self.scaler = scaler
        self.threshold = threshold
        self.meta = meta

    def to_files(self):
        files = {"model.json": json.dumps(dict(self.model.to_dict(), threshold=self.threshold)),
                 "features.json": json.dumps(FEATURE_NAMES),
                 "scaler.json": json.dumps(self.scaler.to_dict())}
        files["meta.json"] = json.dumps(dict(self.meta, sha256=digest(files)))
        return files

    def save(self, folder):
        folder = Path(folder)
        folder.mkdir(parents=True, exist_ok=True)
        for name, text in self.to_files().items():
            (folder / name).write_text(text, encoding="utf-8")

    @staticmethod
    def from_files(files, code_version):
        raise NotImplementedError("stage 6")

    @staticmethod
    def load(folder, code_version):
        folder = Path(folder)
        files = {p.name: p.read_text(encoding="utf-8") for p in folder.glob("*.json")}
        return Bundle.from_files(files, code_version)
