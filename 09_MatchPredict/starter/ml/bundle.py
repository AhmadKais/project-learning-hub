"""The model bundle: model.json (ratings, W, b, K, H) and meta.json with its sha256. JSON, never pickle."""
import hashlib
import json
import shutil
import time
from pathlib import Path


class BundleError(Exception):
    pass


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def save_bundle(folder, rater, net, cfg, continents, results=None):
    raise NotImplementedError("stage 6a")


def load_bundle(folder):
    raise NotImplementedError("stage 6a")


def save_ratings(folder, model, ratings):
    """New results moved the ratings: write them into the server's bundle, so a restart keeps them."""
    folder = Path(folder)
    model["ratings"] = {t: round(r, 2) for t, r in sorted(ratings.items())}
    (folder / "model.json").write_text(json.dumps(model), encoding="utf-8")
    meta = json.loads((folder / "meta.json").read_text(encoding="utf-8"))
    meta["sha256"] = sha(folder / "model.json")
    (folder / "meta.json").write_text(json.dumps(meta, indent=1), encoding="utf-8")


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
