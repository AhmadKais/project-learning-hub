"""The model bundle: model.json (the preprocessor, both models, the threshold) and meta.json with its sha256."""
import hashlib
import json
import shutil
import time
from pathlib import Path

NEEDED = {"model_version", "main", "threshold", "preprocessor", "logistic", "network"}


class BundleError(Exception):
    pass


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def save_bundle(folder, pre, logistic, network, main, threshold, cfg, results=None):
    raise NotImplementedError("stage 6a")


def load_bundle(folder):
    raise NotImplementedError("stage 6a")


def unpack(folder, model_text, meta_text):
    """Write a bundle that came over the network to a NEW folder and check it there."""
    folder = Path(folder)
    folder.mkdir(parents=True)
    (folder / "model.json").write_text(model_text, encoding="utf-8")
    (folder / "meta.json").write_text(meta_text, encoding="utf-8")
    try:
        return load_bundle(folder)
    except (BundleError, ValueError, KeyError, TypeError, AttributeError) as e:
        shutil.rmtree(folder, ignore_errors=True)
        raise BundleError(f"bundle refused, the old model stays: {e}")
