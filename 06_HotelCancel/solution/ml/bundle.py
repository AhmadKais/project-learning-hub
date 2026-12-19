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
        h = hashlib.sha256()
        for name in ["model.npz", "encoder.json"]:
            h.update((Path(folder) / name).read_bytes())
        return h.hexdigest()

    def save(self, folder):
        folder = Path(folder)
        folder.mkdir(parents=True, exist_ok=True)
        np.savez(folder / "model.npz", **self.model.get_params())
        meta = {"kind": self.model.kind, "hidden": getattr(self.model, "hidden", 0),
                "threshold": self.threshold, "info": self.info,
                "encoder": self.encoder.to_dict()}
        (folder / "encoder.json").write_text(json.dumps(meta), encoding="utf-8")
        (folder / "bundle.sha256").write_text(Bundle.sha256(folder))

    @staticmethod
    def load(folder):
        folder = Path(folder)
        try:
            saved = (folder / "bundle.sha256").read_text().strip()
            real = Bundle.sha256(folder)
        except OSError:
            raise BundleError("bundle files are missing")
        if saved != real:
            raise BundleError("sha256 does not match, the bundle was changed")
        meta = json.loads((folder / "encoder.json").read_text(encoding="utf-8"))
        encoder = Encoder.from_dict(meta["encoder"])
        model = make_model(meta["kind"], len(encoder.mean), meta["hidden"] or 32)
        with np.load(folder / "model.npz", allow_pickle=False) as params:
            model.set_params(params)
        return Bundle(model, encoder, meta["threshold"], meta["info"])
