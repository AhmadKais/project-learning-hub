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
    h = hashlib.sha256()
    for name in FILES:
        h.update(name.encode() + b"\0" + files[name].encode("utf-8"))
    return h.hexdigest()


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
        missing = [n for n in FILES + ["checksum.txt"] if n not in files]
        if missing:
            raise BundleError(f"missing files: {missing}")
        if checksum(files) != files["checksum.txt"].strip():
            raise BundleError("checksum does not match - the bundle was changed")
        names = json.loads(files["features.json"])
        if names["handcrafted"] != HAND_NAMES:
            raise BundleError("the hand features in the bundle are not the ones in the code")
        fe = FeatureEngineer.from_dict(json.loads(files["vectorizer.json"]), tokenizer)
        if len(fe.vocab) + len(HAND_NAMES) != names["total_dim"]:
            raise BundleError("vector size does not match features.json")
        nb = NBClassifier.from_dict(json.loads(files["nb_model.json"]))
        lr = LogRegClassifier.from_dict(json.loads(files["logreg_model.json"]))
        return ModelBundle(fe, nb, lr, json.loads(files["threshold.json"]),
                           json.loads(files["metrics.json"]), files["version.txt"], names["main"])

    @staticmethod
    def load(folder, tokenizer):
        folder = Path(folder)
        files = {}
        for path in folder.glob("*"):
            if path.name in FILES or path.name == "checksum.txt":
                files[path.name] = path.read_text(encoding="utf-8")
        return ModelBundle.from_files(files, tokenizer)
