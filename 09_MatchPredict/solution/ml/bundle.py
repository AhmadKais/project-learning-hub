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
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    version = cfg.MODEL_VERSION + time.strftime("-%Y%m%d-%H%M%S")   # new for every training
    model = {"model_version": version, "k": rater.k, "h": rater.h, "start": rater.start,
             "importance": rater.importance, "W": net.W.tolist(), "b": net.b.tolist(),
             "ratings": {t: round(r, 2) for t, r in sorted(rater.ratings.items())}, "continents": continents}
    (folder / "model.json").write_text(json.dumps(model), encoding="utf-8")
    meta = {"model_version": version, "created": time.strftime("%Y-%m-%d %H:%M"),
            "results": results or {}, "sha256": sha(folder / "model.json")}
    (folder / "meta.json").write_text(json.dumps(meta, indent=1), encoding="utf-8")
    return folder


def load_bundle(folder):
    folder = Path(folder)
    if not (folder / "model.json").is_file() or not (folder / "meta.json").is_file():
        raise BundleError("model.json or meta.json is missing")
    meta = json.loads((folder / "meta.json").read_text(encoding="utf-8"))
    if sha(folder / "model.json") != meta.get("sha256"):
        raise BundleError("model.json was changed after training - refusing to load")
    model = json.loads((folder / "model.json").read_text(encoding="utf-8"))
    missing = {"model_version", "k", "h", "start", "importance", "W", "b", "ratings"} - set(model)
    if missing:
        raise BundleError(f"missing in model.json: {', '.join(sorted(missing))}")
    if len(model["W"]) != 2 or any(len(row) != 3 for row in model["W"]) or len(model["b"]) != 3:
        raise BundleError("W must be 2 x 3 and b must have 3 numbers")
    if not isinstance(model["ratings"], dict) or not model["ratings"]:
        raise BundleError("no ratings")
    return model, meta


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
