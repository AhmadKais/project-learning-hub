"""The model bundle: a folder of JSON files signed with a sha256 checksum (never pickle)."""
import hashlib
import json
from pathlib import Path

from model.features import FeatureEngineer
from model.hand_features import HAND_NAMES
from model.logreg import LogRegClassifier
from model.naive_bayes import NBClassifier

FILES = ["vectorizer.json", "nb_model.json", "logreg_model.json", "features.json",
         "threshold.json", "metrics.json", "version.txt"]


class BundleError(Exception):
    pass


def checksum(files):
    """files: {name: text}. One sha256 over all files in a fixed order."""
    raise NotImplementedError("stage 6")


class ModelBundle:
    def __init__(self, features, nb, logreg, threshold, metrics, version, main="naive_bayes"):
        self.features = features
        self.models = {"naive_bayes": nb, "logreg": logreg}
        self.threshold = threshold
        self.metrics = metrics
        self.version = version
        self.main = main

    def to_files(self):
        names = {"handcrafted": HAND_NAMES, "tfidf_dim": len(self.features.vocab),
                 "total_dim": len(self.features.vocab) + len(HAND_NAMES), "main": self.main}
        files = {"vectorizer.json": json.dumps(self.features.to_dict()),
                 "nb_model.json": json.dumps(self.models["naive_bayes"].to_dict()),
                 "logreg_model.json": json.dumps(self.models["logreg"].to_dict()),
                 "features.json": json.dumps(names), "threshold.json": json.dumps(self.threshold),
                 "metrics.json": json.dumps(self.metrics), "version.txt": self.version}
        files["checksum.txt"] = checksum(files)
        return files

    def save(self, folder):
        folder = Path(folder)
        folder.mkdir(parents=True, exist_ok=True)
        for name, text in self.to_files().items():
            (folder / name).write_text(text, encoding="utf-8")

    @staticmethod
    def from_files(files, tokenizer):
        raise NotImplementedError("stage 6")

    @staticmethod
    def load(folder, tokenizer):
        folder = Path(folder)
        files = {}
        for path in folder.glob("*"):
            if path.name in FILES or path.name == "checksum.txt":
                files[path.name] = path.read_text(encoding="utf-8")
        return ModelBundle.from_files(files, tokenizer)
