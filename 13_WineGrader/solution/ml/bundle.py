"""The model bundle: four JSON files (never pickle) and the sha256 of each.
The contract between the two machines: the feature names in their order."""
import hashlib
import json
import time
from pathlib import Path

import numpy as np

from ml.errors import BundleError
from ml.scaler import from_dict

FILES = ["train.json", "scaler.json", "model.json"]


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def save_bundle(folder, scaler, X, y, ids, params, weights, cfg, results=None):
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    version = cfg.MODEL_VERSION + time.strftime("-%Y%m%d-%H%M%S")   # new for every training
    parts = {"train.json": {"X": np.round(X, 6).tolist(), "y": [int(v) for v in y], "ids": [int(i) for i in ids]},
             "scaler.json": scaler.to_dict(),
             "model.json": {"features": cfg.FEATURES, "weights": [float(w) for w in weights],
                            "k": int(params["k"]), "p": int(params["p"]), "alpha": float(params["alpha"]),
                            "scaling": scaler.name, "model_version": version}}
    for name, data in parts.items():
        (folder / name).write_text(json.dumps(data), encoding="utf-8")
    meta = {"model_version": version, "created": time.strftime("%Y-%m-%d %H:%M"),
            "wines": len(y), "results": results or {}, "sha256": {f: sha(folder / f) for f in FILES}}
    (folder / "meta.json").write_text(json.dumps(meta, indent=1), encoding="utf-8")
    return folder


class Bundle:
    def __init__(self, train, scaler, model, meta):
        self.X = np.array(train["X"], dtype=float)
        self.y = np.array(train["y"], dtype=int)
        self.ids = np.array(train["ids"], dtype=int)
        self.scaler = from_dict(scaler)
        self.model = model
        self.meta = meta

    @classmethod
    def load(cls, folder, features):
        folder = Path(folder)
        missing = [f for f in FILES + ["meta.json"] if not (folder / f).is_file()]
        if missing:
            raise BundleError(f"missing files: {', '.join(missing)}")
        meta = json.loads((folder / "meta.json").read_text(encoding="utf-8"))
        for f in FILES:
            if sha(folder / f) != meta.get("sha256", {}).get(f):
                raise BundleError(f"{f} was changed after training - refusing to load")
        train, scaler, model = (json.loads((folder / f).read_text(encoding="utf-8")) for f in FILES)
        if model.get("features") != list(features):
            raise BundleError("feature order mismatch - refusing to load")
        b = cls(train, scaler, model, meta)
        d = len(features)
        if b.X.shape != (len(b.y), d) or len(b.ids) != len(b.y) or len(model["weights"]) != d:
            raise BundleError("the sizes inside the bundle do not match")
        if len(b.scaler.a) != d or model["p"] not in (1, 2) or not 1 <= model["k"] <= len(b.y):
            raise BundleError("bad model settings")
        if not set(np.unique(b.y)) <= {0, 1, 2} or min(model["weights"]) < 0:
            raise BundleError("bad labels or weights")
        return b
