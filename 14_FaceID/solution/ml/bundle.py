"""The model package: npy / npz / json files with a sha256 of each. Never pickle."""
import hashlib
import json
from pathlib import Path

import numpy as np

from ml.pca import PCA
from ml.reject import RejectRule
from ml.softmax import SoftmaxClassifier

FILES = ["mean.npy", "faces.npy", "W.npz", "thresholds.json"]


class BundleError(Exception):
    pass


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


class Bundle:
    def __init__(self, pca, model, rule, names, meta):
        self.pca = pca
        self.model = model
        self.rule = rule
        self.names = names
        self.meta = meta

    def save(self, folder):
        folder = Path(folder)
        folder.mkdir(parents=True, exist_ok=True)
        np.save(folder / "mean.npy", self.pca.mean)
        np.save(folder / "faces.npy", self.pca.faces)
        np.savez(folder / "W.npz", W=self.model.W, b=self.model.b, scale=self.pca.scale,
                 values=self.pca.values, total=self.pca.total)
        with open(folder / "thresholds.json", "w", encoding="utf-8") as f:
            json.dump({"t_face": self.rule.t_face, "t_prob": self.rule.t_prob, "names": self.names}, f)
        meta = dict(self.meta, sha256={name: sha256(folder / name) for name in FILES})
        with open(folder / "meta.json", "w", encoding="utf-8") as f:
            json.dump(meta, f, indent=2)

    @staticmethod
    def load(folder):
        folder = Path(folder)
        for name in FILES + ["meta.json"]:
            if not (folder / name).exists():
                raise BundleError(f"missing file {name}")
        meta = json.loads((folder / "meta.json").read_text(encoding="utf-8"))
        for name in FILES:
            if sha256(folder / name) != meta.get("sha256", {}).get(name):
                raise BundleError(f"{name} was changed - its sha256 does not match")
        t = json.loads((folder / "thresholds.json").read_text(encoding="utf-8"))
        w = np.load(folder / "W.npz", allow_pickle=False)
        pca = PCA(len(w["scale"]))
        pca.mean = np.load(folder / "mean.npy", allow_pickle=False)
        pca.faces = np.load(folder / "faces.npy", allow_pickle=False)
        pca.scale, pca.values, pca.total = w["scale"], w["values"], float(w["total"])
        model = SoftmaxClassifier(len(t["names"]))
        model.W, model.b = w["W"], w["b"]
        if pca.faces.shape[1] != model.W.shape[0] or model.W.shape[1] != len(t["names"]):
            raise BundleError("the sizes of the files do not fit together")
        return Bundle(pca, model, RejectRule(t["t_face"], t["t_prob"]), t["names"], meta)
